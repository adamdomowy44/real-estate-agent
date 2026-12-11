"""Per-workspace daily LLM cost budget (U-14).

The budget is a hard stop, not a metric: every call asks the usage ledger how much the
workspace already spent today (UTC) and refuses to run when the configured limit is reached.
Spend is recorded per call (``llm_usage`` table, migration ``0002_llm_usage``).

The ledger is behind a tiny protocol so the gate can be unit-tested without PostgreSQL:

- :class:`SqlUsageStore` - production, backed by ``AsyncSession``,
- :class:`MemoryUsageStore` - tests and local dry runs.

``assert_budget`` raises :class:`BudgetExceeded`; ``budget_exceeded_event`` renders the
envelope that callers publish as the ``llm.budget_exceeded`` SSE event.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any, Protocol
from uuid import UUID, uuid4

DEFAULT_BUDGET_USD = Decimal(0)


class BudgetExceeded(RuntimeError):
    """Raised when a workspace already spent its daily LLM allowance."""

    def __init__(self, workspace_id: UUID, spent: Decimal, limit: Decimal, day: date) -> None:
        super().__init__(
            f"LLM budget exceeded for workspace {workspace_id} on {day.isoformat()}: "
            f"spent {spent} USD of {limit} USD"
        )
        self.workspace_id = workspace_id
        self.spent = spent
        self.limit = limit
        self.day = day


@dataclass(frozen=True)
class TokenUsage:
    """Usage reported by one provider call."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    model: str = "unknown"
    usd: Decimal | None = field(default=None)


@dataclass(frozen=True)
class UsageEntry:
    workspace_id: UUID
    day: date
    model: str
    prompt_tokens: int
    completion_tokens: int
    usd: Decimal
    trace_id: UUID | None = None


class UsageStore(Protocol):
    """Ledger operations required by the budget gate."""

    async def spend(self, workspace_id: UUID, day: date) -> Decimal: ...

    async def add(self, entry: UsageEntry) -> None: ...


class MemoryUsageStore:
    """In-memory ledger used by tests and offline tooling."""

    def __init__(self) -> None:
        self.entries: list[UsageEntry] = []

    async def spend(self, workspace_id: UUID, day: date) -> Decimal:
        total = sum(
            (
                entry.usd
                for entry in self.entries
                if entry.workspace_id == workspace_id and entry.day == day
            ),
            Decimal(0),
        )
        return Decimal(total)

    async def add(self, entry: UsageEntry) -> None:
        self.entries.append(entry)


class SqlUsageStore:
    """Ledger backed by the ``llm_usage`` table."""

    def __init__(self, session: Any) -> None:
        self._session = session

    async def spend(self, workspace_id: UUID, day: date) -> Decimal:
        from sqlalchemy import func, select

        from real_estate_agent.db.models import LlmUsage

        result = await self._session.execute(
            select(func.coalesce(func.sum(LlmUsage.usd), 0)).where(
                LlmUsage.workspace_id == workspace_id, LlmUsage.day == day
            )
        )
        return Decimal(result.scalar_one() or 0)

    async def add(self, entry: UsageEntry) -> None:
        from real_estate_agent.db.models import LlmUsage

        self._session.add(
            LlmUsage(
                workspace_id=entry.workspace_id,
                day=entry.day,
                model=entry.model,
                prompt_tokens=entry.prompt_tokens,
                completion_tokens=entry.completion_tokens,
                usd=entry.usd,
                trace_id=entry.trace_id,
            )
        )
        await self._session.commit()


def today_utc() -> date:
    return datetime.now(UTC).date()


def estimate_usd(usage: TokenUsage) -> Decimal:
    """Return the call cost, using LiteLLM's price table when the provider omits it."""
    if usage.usd is not None:
        return Decimal(usage.usd)
    try:
        import litellm

        prompt_cost, completion_cost = litellm.cost_per_token(
            model=usage.model,
            prompt_tokens=usage.prompt_tokens,
            completion_tokens=usage.completion_tokens,
        )
        return Decimal(str(prompt_cost)) + Decimal(str(completion_cost))
    except Exception:  # noqa: BLE001 - pricing must never break a call
        return DEFAULT_BUDGET_USD


async def assert_budget(
    store: UsageStore,
    workspace_id: UUID,
    limit: Decimal | float | None,
    *,
    day: date | None = None,
) -> None:
    """Raise :class:`BudgetExceeded` when the workspace already exhausted ``limit``."""
    if limit in (None, 0, 0.0):
        return
    limit_decimal = Decimal(str(limit))
    current_day = day or today_utc()
    spent = await store.spend(workspace_id, current_day)
    if spent >= limit_decimal:
        raise BudgetExceeded(workspace_id, spent, limit_decimal, current_day)


async def record_usage(
    store: UsageStore,
    workspace_id: UUID,
    usage: TokenUsage,
    *,
    day: date | None = None,
    trace_id: UUID | None = None,
) -> Decimal:
    """Persist one call and return the charged amount."""
    charged = estimate_usd(usage)
    await store.add(
        UsageEntry(
            workspace_id=workspace_id,
            day=day or today_utc(),
            model=usage.model,
            prompt_tokens=usage.prompt_tokens,
            completion_tokens=usage.completion_tokens,
            usd=charged,
            trace_id=trace_id,
        )
    )
    return charged


def budget_exceeded_event(error: BudgetExceeded, *, resource: str = "llm") -> dict[str, Any]:
    """SSE envelope for ``llm.budget_exceeded`` (same shape as resource events)."""
    return {
        "id": str(uuid4()),
        "event": "llm.budget_exceeded",
        "resource": resource,
        "timestamp": datetime.now(UTC).isoformat(),
        "data": {
            "workspace_id": str(error.workspace_id),
            "spent_usd": str(error.spent),
            "limit_usd": str(error.limit),
            "day": error.day.isoformat(),
        },
        "deleted_id": None,
    }
