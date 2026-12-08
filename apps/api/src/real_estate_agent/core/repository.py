from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any, Literal, Protocol, runtime_checkable
from uuid import UUID

FilterOp = Literal["eq", "ne", "gt", "gte", "lt", "lte", "like"]
SortOrder = Literal["asc", "desc"]


class UniqueConstraintError(Exception):
    """Raised by a repository when a configured unique field conflicts with an existing record."""

    def __init__(self, field: str, value: Any) -> None:
        self.field = field
        self.value = value
        super().__init__(f"Field '{field}' value ({value}) already exists.")


@dataclass(frozen=True, slots=True)
class FilterSpec:
    """Single typed filter criterion produced from validated query parameters."""

    field: str
    op: FilterOp
    value: Any


@dataclass(frozen=True, slots=True)
class ListQuery:
    """Storage-agnostic listing query carrying filters, sorting, and offset pagination."""

    filters: tuple[FilterSpec, ...] = ()
    sort_field: str | None = None
    sort_order: SortOrder = "asc"
    start: int = 0
    limit: int = 20
    decimal_fields: frozenset[str] = frozenset()
    datetime_fields: frozenset[str] = frozenset()


@dataclass(frozen=True, slots=True)
class PageResult:
    """Paginated listing result with total matched count prior to slicing."""

    items: list[dict[str, Any]]
    total: int


@runtime_checkable
class CRUDRepository(Protocol):
    """Async repository contract decoupling CRUDRouter from its persistence engine."""

    async def list(self, query: ListQuery) -> PageResult:
        ...

    async def get(self, item_id: UUID) -> dict[str, Any] | None:
        ...

    async def create(
        self,
        record: dict[str, Any],
        *,
        unique_fields: Sequence[str] = (),
    ) -> dict[str, Any]:
        ...

    async def replace(
        self,
        item_id: UUID,
        record: dict[str, Any],
        *,
        unique_fields: Sequence[str] = (),
    ) -> dict[str, Any] | None:
        ...

    async def patch(
        self,
        item_id: UUID,
        updates: dict[str, Any],
        *,
        unique_fields: Sequence[str] = (),
        validate_merged: Callable[[dict[str, Any]], dict[str, Any]],
    ) -> dict[str, Any] | None:
        ...

    async def delete(self, item_id: UUID) -> bool:
        ...
