"""LLM budget gate: the second call must be rejected when the limit covers only one (U-14)."""

from __future__ import annotations

import asyncio
from decimal import Decimal
from uuid import uuid4

import pytest

from real_estate_agent.llm.budget import (
    BudgetExceeded,
    MemoryUsageStore,
    TokenUsage,
    UsageEntry,
    assert_budget,
    budget_exceeded_event,
)
from real_estate_agent.llm.gateway import structured_call
from real_estate_agent.llm.listing_verifier import VerifiedListingResult

WORKSPACE = uuid4()
DAY = "2026-12-11"


def _completion(cost: str):
    async def complete() -> tuple[VerifiedListingResult, TokenUsage]:
        return (
            VerifiedListingResult(elevator_status="yes", quality_flags=["verified"]),
            TokenUsage(
                prompt_tokens=1_200,
                completion_tokens=180,
                model="openai/gpt-4o-mini",
                usd=Decimal(cost),
            ),
        )

    return complete


def test_second_call_is_rejected_when_budget_covers_only_one() -> None:
    store = MemoryUsageStore()
    events: list[dict] = []

    async def on_exceeded(error: BudgetExceeded) -> None:
        events.append(budget_exceeded_event(error))

    async def scenario() -> None:
        from datetime import date

        day = date.fromisoformat(DAY)
        first = await structured_call(
            completion=_completion("0.02"),
            workspace_id=WORKSPACE,
            store=store,
            budget_usd=0.02,
            day=day,
        )
        assert first.elevator_status == "yes"

        with pytest.raises(BudgetExceeded) as excinfo:
            await structured_call(
                completion=_completion("0.02"),
                workspace_id=WORKSPACE,
                store=store,
                budget_usd=0.02,
                day=day,
                on_budget_exceeded=on_exceeded,
            )
        assert excinfo.value.spent == Decimal("0.02")
        assert excinfo.value.limit == Decimal("0.02")

        assert await store.spend(WORKSPACE, day) == Decimal("0.02")
        assert len(store.entries) == 1  # the rejected call never reached the ledger

    asyncio.run(scenario())

    assert events and events[0]["event"] == "llm.budget_exceeded"
    assert events[0]["data"]["limit_usd"] == "0.02"
    assert events[0]["data"]["workspace_id"] == str(WORKSPACE)


def test_disabled_budget_never_blocks_and_still_records() -> None:
    store = MemoryUsageStore()

    async def scenario() -> None:
        from datetime import date

        day = date.fromisoformat(DAY)
        for _ in range(3):
            await structured_call(
                completion=_completion("1.00"),
                workspace_id=WORKSPACE,
                store=store,
                budget_usd=None,
                day=day,
            )
        assert await store.spend(WORKSPACE, day) == Decimal("3.00")

    asyncio.run(scenario())


def test_budget_is_per_workspace_and_per_day() -> None:
    async def scenario() -> None:
        from datetime import date

        store = MemoryUsageStore()
        day = date.fromisoformat(DAY)
        await store.add(UsageEntry(WORKSPACE, day, "m", 0, 0, Decimal("1.00")))

        with pytest.raises(BudgetExceeded):
            await assert_budget(store, WORKSPACE, 1.0, day=day)
        # another workspace and another day are unaffected
        await assert_budget(store, uuid4(), 0.01, day=day)
        await assert_budget(store, WORKSPACE, 0.01, day=date(2026, 12, 12))

    asyncio.run(scenario())


def test_tokens_are_recorded_for_audit() -> None:
    store = MemoryUsageStore()

    async def scenario() -> None:
        from datetime import date

        await structured_call(
            completion=_completion("0.05"),
            workspace_id=WORKSPACE,
            store=store,
            budget_usd=None,
            day=date.fromisoformat(DAY),
        )

    asyncio.run(scenario())
    entry = store.entries[0]
    assert (entry.prompt_tokens, entry.completion_tokens) == (1_200, 180)
    assert entry.model == "openai/gpt-4o-mini"
