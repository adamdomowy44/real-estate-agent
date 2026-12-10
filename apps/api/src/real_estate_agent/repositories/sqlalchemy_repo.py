"""Production Async SQLAlchemy 2.0 implementation of CRUDRepository.

Install the ``postgres`` optional dependency group (``uv pip install -e ".[postgres]"``)
and wire this repository into ``CRUDRouter(get_repository=...)`` when graduating from
``TinyDBRepository`` to PostgreSQL + Alembic. Zero HTTP route or OpenAPI changes required.
"""

from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any, Generic, TypeVar
from uuid import UUID

from sqlalchemy import asc, desc, func, nullslast, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from real_estate_agent.core.repository import (
    FilterSpec,
    ListQuery,
    PageResult,
    UniqueConstraintError,
)

ModelT = TypeVar("ModelT")


class AsyncSQLAlchemyRepository(Generic[ModelT]):
    """Drop-in PostgreSQL/SQLAlchemy 2.0 async repository implementing CRUDRepository."""

    def __init__(self, session: AsyncSession, model: type[ModelT]) -> None:
        self._session = session
        self._model = model

    @staticmethod
    def _to_dict(instance: Any) -> dict[str, Any]:
        return {
            col.name: getattr(instance, col.name)
            for col in instance.__table__.columns
        }

    @staticmethod
    def _coerce_value(column: Any, value: Any) -> Any:
        if value is None:
            return None
        try:
            python_type = column.type.python_type
        except NotImplementedError:
            return value
        if python_type is UUID and isinstance(value, str):
            return UUID(value)
        if python_type is datetime and isinstance(value, str):
            return datetime.fromisoformat(value)
        if python_type is Decimal and isinstance(value, str):
            return Decimal(value)
        return value

    def _coerce_record(self, record: dict[str, Any]) -> dict[str, Any]:
        columns = self._model.__table__.columns
        return {
            key: self._coerce_value(columns[key], value)
            for key, value in record.items()
            if key in columns
        }

    def _apply_filters(self, stmt: Any, filters: tuple[FilterSpec, ...]) -> Any:
        for spec in filters:
            col = getattr(self._model, spec.field)
            if spec.op == "eq":
                stmt = stmt.where(col == spec.value)
            elif spec.op == "ne":
                stmt = stmt.where(col.is_distinct_from(spec.value))
            elif spec.op == "gt":
                stmt = stmt.where(col > spec.value)
            elif spec.op == "gte":
                stmt = stmt.where(col >= spec.value)
            elif spec.op == "lt":
                stmt = stmt.where(col < spec.value)
            elif spec.op == "lte":
                stmt = stmt.where(col <= spec.value)
            elif spec.op == "like":
                stmt = stmt.where(col.ilike(f"%{spec.value}%"))
        return stmt

    async def list(self, query: ListQuery) -> PageResult:
        base = self._apply_filters(select(self._model), query.filters)
        count_stmt = select(func.count()).select_from(base.subquery())
        total = int((await self._session.execute(count_stmt)).scalar_one())

        if query.sort_field:
            col = getattr(self._model, query.sort_field)
            order_expr = desc(col) if query.sort_order == "desc" else asc(col)
            base = base.order_by(nullslast(order_expr))

        rows = (
            await self._session.execute(base.offset(query.start).limit(query.limit))
        ).scalars().all()
        return PageResult(items=[self._to_dict(row) for row in rows], total=total)

    async def get(self, item_id: UUID) -> dict[str, Any] | None:
        row = await self._session.get(self._model, item_id)
        return self._to_dict(row) if row is not None else None

    async def create(
        self,
        record: dict[str, Any],
        *,
        unique_fields: Sequence[str] = (),
    ) -> dict[str, Any]:
        instance = self._model(**self._coerce_record(record))
        self._session.add(instance)
        try:
            await self._session.commit()
            await self._session.refresh(instance)
        except IntegrityError as exc:
            await self._session.rollback()
            field = unique_fields[0] if unique_fields else "unique_field"
            raise UniqueConstraintError(field=field, value=record.get(field)) from exc
        return self._to_dict(instance)

    async def replace(
        self,
        item_id: UUID,
        record: dict[str, Any],
        *,
        unique_fields: Sequence[str] = (),
    ) -> dict[str, Any] | None:
        instance = await self._session.get(self._model, item_id)
        if instance is None:
            return None
        for key, value in self._coerce_record(record).items():
            if key in {"id", "created_at"}:
                continue
            setattr(instance, key, value)
        try:
            await self._session.commit()
            await self._session.refresh(instance)
        except IntegrityError as exc:
            await self._session.rollback()
            field = unique_fields[0] if unique_fields else "unique_field"
            raise UniqueConstraintError(field=field, value=record.get(field)) from exc
        return self._to_dict(instance)

    async def patch(
        self,
        item_id: UUID,
        updates: dict[str, Any],
        *,
        unique_fields: Sequence[str] = (),
        validate_merged: Callable[[dict[str, Any]], dict[str, Any]],
    ) -> dict[str, Any] | None:
        instance = await self._session.get(self._model, item_id)
        if instance is None:
            return None
        merged = {
            **self._to_dict(instance),
            **updates,
            "updated_at": datetime.now(UTC).isoformat(),
        }
        validated = validate_merged(merged)
        for key, value in self._coerce_record(validated).items():
            if key in {"id", "created_at"}:
                continue
            setattr(instance, key, value)
        try:
            await self._session.commit()
            await self._session.refresh(instance)
        except IntegrityError as exc:
            await self._session.rollback()
            field = unique_fields[0] if unique_fields else "unique_field"
            raise UniqueConstraintError(field=field, value=updates.get(field)) from exc
        return self._to_dict(instance)

    async def delete(self, item_id: UUID) -> bool:
        instance = await self._session.get(self._model, item_id)
        if instance is None:
            return False
        await self._session.delete(instance)
        await self._session.commit()
        return True
