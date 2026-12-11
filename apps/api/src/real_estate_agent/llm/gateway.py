"""LiteLLM Router (MOD-01 -> MOD-02 failover) + Instructor StrictModel gateway.

All structured LLM calls go through :func:`structured_call`, the single place that
enforces the per-workspace daily budget and records token/cost usage (U-14).
"""

from collections.abc import Awaitable, Callable
from datetime import date
from typing import Any, TypeVar
from uuid import UUID

from real_estate_agent.config import settings
from real_estate_agent.llm.budget import (
    BudgetExceeded,
    TokenUsage,
    UsageStore,
    assert_budget,
    record_usage,
)

PRIMARY_SLOT = "re-primary"
FALLBACK_SLOT = "re-fallback"


def build_model_list() -> list[dict[str, Any]]:
    """Build LiteLLM Router model_list referencing API keys strictly by env var name."""
    if not settings.llm_main_model or not settings.llm_fb1_model:
        raise RuntimeError(
            "LLM_MAIN_MODEL and LLM_FB1_MODEL must be set (OPEN-02: two distinct providers)."
        )
    return [
        {
            "model_name": PRIMARY_SLOT,
            "litellm_params": {
                "model": settings.llm_main_model,
                "api_key": "os.environ/LLM_MAIN_API_KEY",
            },
        },
        {
            "model_name": FALLBACK_SLOT,
            "litellm_params": {
                "model": settings.llm_fb1_model,
                "api_key": "os.environ/LLM_FB1_API_KEY",
            },
        },
    ]


def create_llm_router(num_retries: int = 2) -> Any:
    """Create LiteLLM Router with automatic failover from primary to distinct fallback."""
    from litellm import Router

    return Router(
        model_list=build_model_list(),
        fallbacks=[{PRIMARY_SLOT: [FALLBACK_SLOT]}],
        num_retries=num_retries,
    )


def create_structured_llm(router: Any | None = None) -> Any:
    """Wrap LiteLLM Router acompletion in Instructor for strict Pydantic v2 validation."""
    import instructor

    active_router = router or create_llm_router()
    return instructor.from_litellm(active_router.acompletion)
StructuredT = TypeVar("StructuredT")


async def structured_call(
    *,
    completion: Callable[[], Awaitable[tuple[StructuredT, TokenUsage]]],
    workspace_id: UUID | None = None,
    store: UsageStore | None = None,
    budget_usd: float | None = None,
    day: date | None = None,
    trace_id: UUID | None = None,
    on_budget_exceeded: Callable[[BudgetExceeded], Awaitable[None]] | None = None,
) -> StructuredT:
    """Run one structured LLM call inside the budget gate and record its usage.

    The caller supplies ``completion`` (a zero-argument coroutine returning the validated
    Pydantic object plus token usage). Keeping the provider call behind a callable lets the
    budget logic be tested without network access and keeps Dag/Hatchet-agnostic.
    """
    limit = budget_usd if budget_usd is not None else settings.llm_budget_usd_per_workspace
    if workspace_id is not None and store is not None:
        try:
            await assert_budget(store, workspace_id, limit, day=day)
        except BudgetExceeded as error:
            if on_budget_exceeded is not None:
                await on_budget_exceeded(error)
            raise

    result, usage = await completion()

    if workspace_id is not None and store is not None:
        await record_usage(store, workspace_id, usage, day=day, trace_id=trace_id)
    return result


def instructor_completer(sllm: Any, schema: type[StructuredT], messages: list[dict[str, Any]]) -> Callable[[], Awaitable[tuple[StructuredT, TokenUsage]]]:
    """Adapt an Instructor client into the ``completion`` callable expected by structured_call."""

    async def complete() -> tuple[StructuredT, TokenUsage]:
        raw = await sllm.create(response_model=schema, messages=messages)
        parsed = raw if isinstance(raw, schema) else schema.model_validate(raw)
        usage = getattr(raw, "usage", None) or getattr(
            getattr(raw, "_raw_response", None), "usage", None
        )
        return parsed, TokenUsage(
            prompt_tokens=int(getattr(usage, "prompt_tokens", 0) or 0),
            completion_tokens=int(getattr(usage, "completion_tokens", 0) or 0),
            model=str(getattr(usage, "model", None) or settings.llm_main_model or "unknown"),
        )

    return complete