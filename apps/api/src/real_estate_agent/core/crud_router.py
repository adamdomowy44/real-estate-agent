import asyncio
import json
import types
from collections.abc import AsyncIterator, Callable
from datetime import UTC, date, datetime
from decimal import Decimal
from enum import Enum
from typing import Annotated, Any, Generic, Literal, TypeVar, Union, get_args, get_origin
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, Response, status
from pydantic import BaseModel, ConfigDict, Field, create_model

from real_estate_agent.core.events import (
    EventBroker,
    SSEResponse,
    build_resource_event_model,
    format_sse_frame,
    make_heartbeat_event,
)
from real_estate_agent.core.repository import (
    CRUDRepository,
    FilterOp,
    FilterSpec,
    ListQuery,
    SortOrder,
    UniqueConstraintError,
)
from real_estate_agent.core.trace import current_trace_id

CreateT = TypeVar("CreateT", bound=BaseModel)
UpdateT = TypeVar("UpdateT", bound=BaseModel)
PatchT = TypeVar("PatchT", bound=BaseModel)
ResponseT = TypeVar("ResponseT", bound=BaseModel)

SCALAR_TYPES = (str, int, float, bool, Decimal, datetime, date, UUID, Enum)
COMPARABLE_TYPES = (int, float, Decimal, datetime, date)


class ErrorResponse(BaseModel):
    """Standard error payload emitted by FastAPI HTTPException handlers."""

    detail: str


def _unwrap_optional(annotation: Any) -> Any:
    if get_origin(annotation) in (Union, types.UnionType):
        args = [a for a in get_args(annotation) if a is not type(None)]
        if len(args) == 1:
            return args[0]
    return annotation


def _trace_id_str() -> str | None:
    trace_id = current_trace_id()
    return str(trace_id) if trace_id else None


def _is_scalar(annotation: Any) -> bool:
    return isinstance(annotation, type) and issubclass(annotation, SCALAR_TYPES)


def _metadata_value(metadata: Any, attr: str) -> Any:
    """Return the first constraint value (e.g. `max_digits`) from Pydantic field metadata."""
    for item in metadata or ():
        if hasattr(item, attr):
            return getattr(item, attr)
    return None


class CRUDRouter(APIRouter, Generic[CreateT, UpdateT, PatchT, ResponseT]):
    """Async, storage-agnostic FastAPI CRUD router factory with OpenAPI 3.1 queries and SSE."""

    def __init__(
        self,
        *,
        get_repository: Callable[..., CRUDRepository],
        create_schema: type[CreateT],
        patch_schema: type[PatchT],
        response_schema: type[ResponseT],
        update_schema: type[UpdateT] | None = None,
        unique_fields: list[str] | None = None,
        default_limit: int = 20,
        max_limit: int = 100,
        get_event_broker: Callable[..., EventBroker] | None = None,
        event_channel: str | None = None,
        sse_heartbeat_seconds: float = 15.0,
        sse_retry_ms: int = 3000,
        **router_kwargs: Any,
    ) -> None:
        super().__init__(**router_kwargs)
        self.get_repository = get_repository
        self.create_schema = create_schema
        self.update_schema = update_schema or create_schema
        self.patch_schema = patch_schema
        self.response_schema = response_schema
        self.unique_fields = tuple(unique_fields or ())
        self.default_limit = default_limit
        self.max_limit = max_limit
        self.get_event_broker = get_event_broker
        self.event_channel = (
            event_channel
            or (self.prefix.strip("/") if self.prefix else None)
            or response_schema.__name__.lower()
        )
        self.sse_heartbeat_seconds = sse_heartbeat_seconds
        self.sse_retry_ms = sse_retry_ms

        self._register_routes()

    def _build_query_model(
        self,
    ) -> tuple[
        type[BaseModel],
        dict[str, tuple[str, FilterOp]],
        frozenset[str],
        frozenset[str],
    ]:
        fields: dict[str, Any] = {}
        registry: dict[str, tuple[str, FilterOp]] = {}
        sortable: list[str] = []
        decimal_fields: set[str] = set()
        datetime_fields: set[str] = set()

        for name, info in self.response_schema.model_fields.items():
            base_type = _unwrap_optional(info.annotation)
            if not _is_scalar(base_type):
                continue

            sortable.append(name)
            decimal_bounds: tuple[Decimal, Decimal] | None = None
            if issubclass(base_type, Decimal):
                decimal_fields.add(name)
                max_digits = _metadata_value(info.metadata, "max_digits")
                decimal_places = _metadata_value(info.metadata, "decimal_places")
                if max_digits is not None and decimal_places is not None:
                    bound = Decimal(10) ** (max_digits - decimal_places) - Decimal(10) ** (
                        -decimal_places
                    )
                    decimal_bounds = (-bound, bound)
            elif issubclass(base_type, datetime):
                datetime_fields.add(name)

            ops: list[tuple[str, FilterOp, Any, str]] = [
                (name, "eq", base_type, f"Filter by exact '{name}'"),
                (f"{name}_ne", "ne", base_type, f"Exclude records matching '{name}'"),
            ]

            if issubclass(base_type, COMPARABLE_TYPES) and base_type is not bool:
                ops.extend(
                    [
                        (f"{name}_gt", "gt", base_type, f"Filter '{name}' greater than"),
                        (f"{name}_gte", "gte", base_type, f"Filter '{name}' greater than or equal"),
                        (f"{name}_lt", "lt", base_type, f"Filter '{name}' less than"),
                        (f"{name}_lte", "lte", base_type, f"Filter '{name}' less than or equal"),
                    ]
                )

            if base_type is str:
                ops.append((f"{name}_like", "like", str, f"Case-insensitive substring match on '{name}'"))

            for param_name, op_code, param_type, desc in ops:
                registry[param_name] = (name, op_code)
                constraints = (
                    {"ge": decimal_bounds[0], "le": decimal_bounds[1]}
                    if decimal_bounds is not None
                    else {}
                )
                if param_type is str:
                    # NUL bytes are rejected by PostgreSQL text columns; fail fast with 422
                    # instead of letting asyncpg raise DataError (HTTP 500).
                    constraints["pattern"] = r"^[^\x00]*$"
                fields[param_name] = (
                    param_type | None,
                    Field(default=None, description=desc, **constraints),
                )

        fields["crud_start"] = (
            int,
            Field(
                default=0,
                ge=0,
                le=1_000_000,
                alias="_start",
                description="Pagination offset",
            ),
        )
        fields["crud_limit"] = (
            int,
            Field(
                default=self.default_limit,
                ge=1,
                le=self.max_limit,
                alias="_limit",
                description="Maximum number of records to return",
            ),
        )
        fields["crud_order"] = (
            Literal["asc", "desc"],
            Field(default="asc", alias="_order", description="Sort direction"),
        )

        if sortable:
            sort_literal = Literal.__getitem__(tuple(sortable))
            fields["crud_sort"] = (
                sort_literal | None,
                Field(default=None, alias="_sort", description="Field name to sort by"),
            )

        model_name = f"{self.response_schema.__name__}QueryParams"
        query_model = create_model(
            model_name,
            __config__=ConfigDict(extra="forbid"),
            **fields,
        )
        return (
            query_model,
            registry,
            frozenset(decimal_fields),
            frozenset(datetime_fields),
        )

    @staticmethod
    def _raise_not_found(item_id: UUID) -> HTTPException:
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Resource {item_id} not found.",
        )

    def _make_event_payload(
        self,
        event_name: Literal["created", "updated", "deleted"],
        *,
        data: dict[str, Any] | None = None,
        deleted_id: UUID | None = None,
    ) -> dict[str, Any]:
        return {
            "id": str(uuid4()),
            "event": event_name,
            "resource": self.event_channel,
            "timestamp": datetime.now(UTC).isoformat(),
            "data": data,
            "deleted_id": str(deleted_id) if deleted_id is not None else None,
            "trace_id": _trace_id_str(),
        }

    def _register_routes(self) -> None:
        resp_cls = self.response_schema
        create_cls = self.create_schema
        update_cls = self.update_schema
        patch_cls = self.patch_schema
        repo_dep = Annotated[CRUDRepository, Depends(self.get_repository)]
        channel = self.event_channel

        if self.get_event_broker is not None:
            broker_dep = Annotated[EventBroker | None, Depends(self.get_event_broker)]
        else:
            def _no_broker() -> EventBroker | None:
                return None

            broker_dep = Annotated[EventBroker | None, Depends(_no_broker)]

        query_model, registry, decimal_fields, datetime_fields = self._build_query_model()
        query_dep = Annotated[query_model, Query()]  # type: ignore[valid-type]

        list_resp: dict[int | str, dict[str, Any]] = {
            status.HTTP_200_OK: {
                "description": "List of matching resources",
                "headers": {
                    "X-Total-Count": {
                        "description": "Total number of records matching active filters before pagination",
                        "schema": {"type": "integer"},
                    }
                },
            }
        }
        not_found_resp: dict[int | str, dict[str, Any]] = {
            status.HTTP_404_NOT_FOUND: {
                "model": ErrorResponse,
                "description": "Resource not found",
            },
        }
        conflict_resp: dict[int | str, dict[str, Any]] = (
            {
                status.HTTP_409_CONFLICT: {
                    "model": ErrorResponse,
                    "description": "Unique field constraint violation",
                }
            }
            if self.unique_fields
            else {}
        )

        @self.get(
            "",
            response_model=list[resp_cls],  # type: ignore[valid-type]
            responses=list_resp,
            summary="List resources with dynamic filtering, sorting, and pagination",
        )
        async def list_items(
            response: Response,
            repo: repo_dep,
            params: query_dep,
        ) -> list[dict[str, Any]]:
            start: int = params.crud_start
            limit: int = params.crud_limit
            order: SortOrder = params.crud_order
            sort_field: str | None = getattr(params, "crud_sort", None)

            raw_filters = params.model_dump(
                exclude={"crud_start", "crud_limit", "crud_order", "crud_sort"},
                exclude_none=True,
            )
            active_filters = tuple(
                FilterSpec(field=registry[k][0], op=registry[k][1], value=v)
                for k, v in raw_filters.items()
                if k in registry
            )

            page = await repo.list(
                ListQuery(
                    filters=active_filters,
                    sort_field=sort_field,
                    sort_order=order,
                    start=start,
                    limit=limit,
                    decimal_fields=decimal_fields,
                    datetime_fields=datetime_fields,
                )
            )
            response.headers["X-Total-Count"] = str(page.total)
            return page.items

        if self.get_event_broker is not None:
            event_model = build_resource_event_model(resp_cls)
            heartbeat_interval = self.sse_heartbeat_seconds
            retry_ms = self.sse_retry_ms

            @self.get(
                "/events",
                response_class=SSEResponse,
                response_model=None,
                responses={
                    status.HTTP_200_OK: {
                        "model": event_model,
                        "description": (
                            "Server-Sent Events stream (text/event-stream). Each SSE data frame "
                            f"contains a JSON-serialized {event_model.__name__} envelope."
                        ),
                        "headers": {
                            "Cache-Control": {"schema": {"type": "string", "example": "no-cache"}},
                            "X-Accel-Buffering": {"schema": {"type": "string", "example": "no"}},
                        },
                    }
                },
                summary="Stream real-time resource mutations via Server-Sent Events (SSE)",
            )
            async def stream_events(
                request: Request,
                broker: Annotated[EventBroker, Depends(self.get_event_broker)],
                last_event_id: Annotated[
                    str | None,
                    Header(
                        alias="Last-Event-ID",
                        description="Resume SSE stream after this event UUID",
                    ),
                ] = None,
                max_events: Annotated[
                    int | None,
                    Query(
                        alias="_max_events",
                        ge=1,
                        le=1000,
                        description="Optional limit on emitted SSE frames before closing stream",
                    ),
                ] = None,
            ) -> SSEResponse:
                async def event_generator() -> AsyncIterator[str]:
                    emitted = 0
                    subscription = broker.subscribe(channel, last_event_id=last_event_id)
                    iterator = subscription.__aiter__()
                    try:
                        initial = make_heartbeat_event(channel)
                        yield format_sse_frame(
                            event_id=str(initial["id"]),
                            event_name=str(initial["event"]),
                            data_json=json.dumps(initial),
                            retry_ms=retry_ms,
                        )
                        emitted += 1
                        if max_events is not None and emitted >= max_events:
                            return

                        while True:
                            if await request.is_disconnected():
                                break
                            try:
                                event = await asyncio.wait_for(
                                    iterator.__anext__(),
                                    timeout=heartbeat_interval,
                                )
                            except TimeoutError:
                                event = make_heartbeat_event(channel)
                            except StopAsyncIteration:
                                break

                            yield format_sse_frame(
                                event_id=str(event["id"]),
                                event_name=str(event["event"]),
                                data_json=json.dumps(event),
                            )
                            emitted += 1
                            if max_events is not None and emitted >= max_events:
                                break
                    except asyncio.CancelledError:
                        return
                    finally:
                        aclose = getattr(subscription, "aclose", None)
                        if aclose is not None:
                            await aclose()

                return SSEResponse(
                    event_generator(),
                    headers={
                        "Cache-Control": "no-cache",
                        "Connection": "keep-alive",
                        "X-Accel-Buffering": "no",
                    },
                )

        @self.get(
            "/{item_id}",
            response_model=resp_cls,
            responses=not_found_resp,
            summary="Get a single resource by ID",
        )
        async def get_item(item_id: UUID, repo: repo_dep) -> dict[str, Any]:
            record = await repo.get(item_id)
            if record is None:
                raise self._raise_not_found(item_id)
            return record

        @self.post(
            "",
            response_model=resp_cls,
            status_code=status.HTTP_201_CREATED,
            responses=conflict_resp,
            summary="Create a new resource",
        )
        async def create_item(
            payload: create_cls,  # type: ignore[valid-type]
            repo: repo_dep,
            broker: broker_dep,
        ) -> dict[str, Any]:
            now = datetime.now(UTC)
            record = resp_cls(
                id=uuid4(),
                created_at=now,
                updated_at=now,
                **payload.model_dump(),
            ).model_dump(mode="json")
            try:
                created = await repo.create(record, unique_fields=self.unique_fields)
            except UniqueConstraintError as exc:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=str(exc),
                ) from exc
            if broker is not None:
                await broker.publish(channel, self._make_event_payload("created", data=created))
            return created

        @self.put(
            "/{item_id}",
            response_model=resp_cls,
            responses={**not_found_resp, **conflict_resp},
            summary="Replace an existing resource",
        )
        async def replace_item(
            item_id: UUID,
            payload: update_cls,  # type: ignore[valid-type]
            repo: repo_dep,
            broker: broker_dep,
        ) -> dict[str, Any]:
            now = datetime.now(UTC)
            record = resp_cls(
                id=item_id,
                created_at=now,
                updated_at=now,
                **payload.model_dump(),
            ).model_dump(mode="json")
            try:
                updated = await repo.replace(item_id, record, unique_fields=self.unique_fields)
            except UniqueConstraintError as exc:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=str(exc),
                ) from exc
            if updated is None:
                raise self._raise_not_found(item_id)
            if broker is not None:
                await broker.publish(channel, self._make_event_payload("updated", data=updated))
            return updated

        @self.patch(
            "/{item_id}",
            response_model=resp_cls,
            responses={**not_found_resp, **conflict_resp},
            summary="Partially update an existing resource",
        )
        async def patch_item(
            item_id: UUID,
            payload: patch_cls,  # type: ignore[valid-type]
            repo: repo_dep,
            broker: broker_dep,
        ) -> dict[str, Any]:
            updates = payload.model_dump(mode="json", exclude_unset=True)

            def _validate_merged(merged: dict[str, Any]) -> dict[str, Any]:
                return resp_cls.model_validate(merged).model_dump(mode="json")

            try:
                updated = await repo.patch(
                    item_id,
                    updates,
                    unique_fields=self.unique_fields,
                    validate_merged=_validate_merged,
                )
            except UniqueConstraintError as exc:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=str(exc),
                ) from exc
            if updated is None:
                raise self._raise_not_found(item_id)
            if broker is not None:
                await broker.publish(channel, self._make_event_payload("updated", data=updated))
            return updated

        @self.delete(
            "/{item_id}",
            status_code=status.HTTP_204_NO_CONTENT,
            responses=not_found_resp,
            summary="Delete a resource by ID",
        )
        async def delete_item(
            item_id: UUID,
            repo: repo_dep,
            broker: broker_dep,
        ) -> None:
            deleted = await repo.delete(item_id)
            if not deleted:
                raise self._raise_not_found(item_id)
            if broker is not None:
                await broker.publish(channel, self._make_event_payload("deleted", deleted_id=item_id))
