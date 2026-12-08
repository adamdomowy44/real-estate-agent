import operator
from collections.abc import Callable, Sequence
from datetime import UTC, date, datetime
from decimal import Decimal
from enum import Enum
from threading import Lock
from typing import Any
from uuid import UUID

import anyio
from fastapi import Request
from tinydb import Query as TinyQuery
from tinydb.table import Table

from real_estate_agent.core.repository import (
    FilterOp,
    FilterSpec,
    ListQuery,
    PageResult,
    UniqueConstraintError,
)

OPS: dict[FilterOp, Callable[[Any, Any], bool]] = {
    "eq": operator.eq,
    "ne": operator.ne,
    "gt": operator.gt,
    "gte": operator.ge,
    "lt": operator.lt,
    "lte": operator.le,
    "like": lambda a, b: str(b).lower() in str(a).lower(),
}


def _to_utc_datetime(value: datetime | str) -> datetime:
    dt = datetime.fromisoformat(value) if isinstance(value, str) else value
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def _normalize_target_for_json(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, datetime):
        return _to_utc_datetime(value)
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, UUID):
        return str(value)
    return value


class TinyDBRepository:
    """Thread-safe async CRUDRepository backed by TinyDB for stateful UX prototyping."""

    def __init__(self, table: Table, lock: Lock) -> None:
        self._table = table
        self._lock = lock

    @staticmethod
    def _matches(record: dict[str, Any], filters: tuple[FilterSpec, ...]) -> bool:
        for spec in filters:
            val = record.get(spec.field)
            if val is None:
                if spec.op == "ne":
                    continue
                return False

            target = _normalize_target_for_json(spec.value)
            if isinstance(target, Decimal):
                val = Decimal(str(val))
            elif isinstance(target, datetime):
                val = _to_utc_datetime(val)

            if not OPS[spec.op](val, target):
                return False
        return True

    @staticmethod
    def _sort(records: list[dict[str, Any]], query: ListQuery) -> list[dict[str, Any]]:
        field = query.sort_field
        if not field:
            return records

        non_null = [r for r in records if r.get(field) is not None]
        nulls = [r for r in records if r.get(field) is None]

        if field in query.decimal_fields:
            key_fn: Callable[[dict[str, Any]], Any] = lambda r: Decimal(str(r[field]))
        elif field in query.datetime_fields:
            key_fn = lambda r: _to_utc_datetime(r[field])
        else:
            key_fn = lambda r: r[field]

        return sorted(non_null, key=key_fn, reverse=(query.sort_order == "desc")) + nulls

    def _check_uniqueness_sync(
        self,
        data: dict[str, Any],
        unique_fields: Sequence[str],
        exclude_id: str | None = None,
    ) -> None:
        if not unique_fields:
            return

        q = TinyQuery()
        for field in unique_fields:
            if (val := data.get(field)) is None:
                continue
            cond = (q[field] == val) & (q.id != exclude_id) if exclude_id else (q[field] == val)
            if self._table.contains(cond):
                raise UniqueConstraintError(field=field, value=val)

    def _list_sync(self, query: ListQuery) -> PageResult:
        with self._lock:
            records = self._table.all()

        if query.filters:
            records = [r for r in records if self._matches(r, query.filters)]

        total = len(records)
        ordered = self._sort(records, query)
        return PageResult(items=ordered[query.start : query.start + query.limit], total=total)

    def _get_sync(self, item_id: UUID) -> dict[str, Any] | None:
        with self._lock:
            record = self._table.get(TinyQuery().id == str(item_id))
            return dict(record) if record is not None else None

    def _create_sync(
        self,
        record: dict[str, Any],
        unique_fields: Sequence[str],
    ) -> dict[str, Any]:
        with self._lock:
            self._check_uniqueness_sync(record, unique_fields)
            self._table.insert(record)
            return dict(record)

    def _replace_sync(
        self,
        item_id: UUID,
        record: dict[str, Any],
        unique_fields: Sequence[str],
    ) -> dict[str, Any] | None:
        item_id_str = str(item_id)
        with self._lock:
            existing = self._table.get(TinyQuery().id == item_id_str)
            if existing is None:
                return None
            self._check_uniqueness_sync(record, unique_fields, exclude_id=item_id_str)
            updated = {
                **record,
                "id": item_id_str,
                "created_at": existing["created_at"],
            }
            self._table.update(updated, TinyQuery().id == item_id_str)
            return dict(updated)

    def _patch_sync(
        self,
        item_id: UUID,
        updates: dict[str, Any],
        unique_fields: Sequence[str],
        validate_merged: Callable[[dict[str, Any]], dict[str, Any]],
    ) -> dict[str, Any] | None:
        item_id_str = str(item_id)
        with self._lock:
            existing = self._table.get(TinyQuery().id == item_id_str)
            if existing is None:
                return None
            self._check_uniqueness_sync(updates, unique_fields, exclude_id=item_id_str)
            merged = {
                **existing,
                **updates,
                "updated_at": datetime.now(UTC).isoformat(),
            }
            validated = validate_merged(merged)
            self._table.update(validated, TinyQuery().id == item_id_str)
            return dict(validated)

    def _delete_sync(self, item_id: UUID) -> bool:
        with self._lock:
            return bool(self._table.remove(TinyQuery().id == str(item_id)))

    async def list(self, query: ListQuery) -> PageResult:
        return await anyio.to_thread.run_sync(self._list_sync, query)

    async def get(self, item_id: UUID) -> dict[str, Any] | None:
        return await anyio.to_thread.run_sync(self._get_sync, item_id)

    async def create(
        self,
        record: dict[str, Any],
        *,
        unique_fields: Sequence[str] = (),
    ) -> dict[str, Any]:
        return await anyio.to_thread.run_sync(self._create_sync, record, unique_fields)

    async def replace(
        self,
        item_id: UUID,
        record: dict[str, Any],
        *,
        unique_fields: Sequence[str] = (),
    ) -> dict[str, Any] | None:
        return await anyio.to_thread.run_sync(self._replace_sync, item_id, record, unique_fields)

    async def patch(
        self,
        item_id: UUID,
        updates: dict[str, Any],
        *,
        unique_fields: Sequence[str] = (),
        validate_merged: Callable[[dict[str, Any]], dict[str, Any]],
    ) -> dict[str, Any] | None:
        return await anyio.to_thread.run_sync(
            self._patch_sync,
            item_id,
            updates,
            unique_fields,
            validate_merged,
        )

    async def delete(self, item_id: UUID) -> bool:
        return await anyio.to_thread.run_sync(self._delete_sync, item_id)


def make_tinydb_repository_dependency(
    table_name: str,
    *,
    db_attr: str = "db",
    lock_attr: str = "db_lock",
) -> Callable[[Request], TinyDBRepository]:
    """FastAPI dependency resolving a TinyDBRepository from lifespan-managed app.state."""

    def _get_repository(request: Request) -> TinyDBRepository:
        db = getattr(request.app.state, db_attr)
        lock = getattr(request.app.state, lock_attr)
        return TinyDBRepository(table=db.table(table_name), lock=lock)

    _get_repository.__name__ = f"get_{table_name}_repository"
    return _get_repository
