import asyncio
from collections import deque
from collections.abc import AsyncIterator, Callable
from datetime import UTC, datetime
from typing import Any, Literal, Protocol, runtime_checkable
from uuid import UUID, uuid4

from fastapi import Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, create_model

from real_estate_agent.core.trace import current_trace_id

EventType = Literal["created", "updated", "deleted", "heartbeat"]


class SSEResponse(StreamingResponse):
    """StreamingResponse specialization declaring text/event-stream for OpenAPI 3.1."""

    media_type = "text/event-stream"


def build_resource_event_model(response_schema: type[BaseModel]) -> type[BaseModel]:
    """Synthesize a named Pydantic v2 SSE event envelope for OpenAPI 3.1 components.schemas."""
    base_name = response_schema.__name__.removesuffix("Response") or response_schema.__name__
    model_name = f"{base_name}Event"
    return create_model(
        model_name,
        id=(UUID, Field(description="Unique event identifier (used for Last-Event-ID replay)")),
        event=(EventType, Field(description="SSE event type name")),
        resource=(str, Field(description="Target resource channel name")),
        timestamp=(datetime, Field(description="UTC event creation timestamp")),
        data=(
            response_schema | None,
            Field(default=None, description="Serialized resource payload for created/updated events"),
        ),
        deleted_id=(
            UUID | None,
            Field(default=None, description="Deleted resource UUID for deleted events"),
        ),
    )


def format_sse_frame(
    *,
    event_id: str,
    event_name: str,
    data_json: str,
    retry_ms: int | None = None,
) -> str:
    """Format a single WHATWG Server-Sent Events wire frame."""
    lines = [
        f"id: {event_id}",
        f"event: {event_name}",
    ]
    if retry_ms is not None:
        lines.append(f"retry: {retry_ms}")
    for data_line in data_json.splitlines() or [""]:
        lines.append(f"data: {data_line}")
    return "\n".join(lines) + "\n\n"


def _trace_id_str() -> str | None:
    trace_id = current_trace_id()
    return str(trace_id) if trace_id else None


def make_heartbeat_event(resource: str) -> dict[str, Any]:
    """Build a standard typed heartbeat envelope."""
    return {
        "id": str(uuid4()),
        "event": "heartbeat",
        "resource": resource,
        "timestamp": datetime.now(UTC).isoformat(),
        "data": None,
        "deleted_id": None,
        "trace_id": _trace_id_str(),
    }


@runtime_checkable
class EventBroker(Protocol):
    """Async pub/sub broker contract decoupling CRUDRouter SSE from transport backend."""

    async def publish(self, channel: str, event: dict[str, Any]) -> None:
        ...

    def subscribe(
        self,
        channel: str,
        *,
        last_event_id: str | None = None,
    ) -> AsyncIterator[dict[str, Any]]:
        ...


class InMemoryEventBroker:
    """In-process asyncio.Queue EventBroker with bounded Last-Event-ID replay history."""

    def __init__(self, *, history_size: int = 100, queue_maxsize: int = 256) -> None:
        self._history_size = history_size
        self._queue_maxsize = queue_maxsize
        self._channels: dict[str, set[asyncio.Queue[dict[str, Any]]]] = {}
        self._history: dict[str, deque[dict[str, Any]]] = {}

    async def publish(self, channel: str, event: dict[str, Any]) -> None:
        history = self._history.setdefault(channel, deque(maxlen=self._history_size))
        history.append(event)

        subscribers = list(self._channels.get(channel, ()))
        for queue in subscribers:
            if queue.full():
                try:
                    queue.get_nowait()
                except asyncio.QueueEmpty:
                    pass
            try:
                queue.put_nowait(event)
            except asyncio.QueueFull:
                pass

    def _replay_since(self, channel: str, last_event_id: str | None) -> list[dict[str, Any]]:
        if not last_event_id:
            return []
        history = list(self._history.get(channel, ()))
        for idx, item in enumerate(history):
            if str(item.get("id")) == last_event_id:
                return history[idx + 1 :]
        return []

    async def subscribe(
        self,
        channel: str,
        *,
        last_event_id: str | None = None,
    ) -> AsyncIterator[dict[str, Any]]:
        queue: asyncio.Queue[dict[str, Any]] = asyncio.Queue(maxsize=self._queue_maxsize)
        subscribers = self._channels.setdefault(channel, set())
        subscribers.add(queue)
        try:
            for missed in self._replay_since(channel, last_event_id):
                yield missed
            while True:
                event = await queue.get()
                yield event
        finally:
            subscribers.discard(queue)
            if not subscribers:
                self._channels.pop(channel, None)


def make_inmemory_broker_dependency(
    *,
    broker_attr: str = "event_broker",
) -> Callable[[Request], InMemoryEventBroker]:
    """FastAPI dependency resolving a shared InMemoryEventBroker from app.state."""

    def _get_event_broker(request: Request) -> InMemoryEventBroker:
        broker = getattr(request.app.state, broker_attr, None)
        if broker is None:
            broker = InMemoryEventBroker()
            setattr(request.app.state, broker_attr, broker)
        return broker

    return _get_event_broker
