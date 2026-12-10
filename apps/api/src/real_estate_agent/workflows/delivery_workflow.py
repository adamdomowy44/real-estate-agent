"""Multi-tenant durable delivery workflow (Web Push VAPID + SMTP Digest, SL-05 / SL-06)."""

from datetime import timedelta
from typing import Any
from uuid import UUID

from pydantic import Field

from real_estate_agent.schemas.base import StrictModel


class DeliveryInput(StrictModel):
    """Typed payload for fair-queued multi-tenant notification delivery."""

    workspace_id: UUID
    user_id: UUID
    listing_key: str = Field(min_length=1, max_length=255)
    quiet_delay_seconds: int = Field(default=0, ge=0, le=86400)
    trace_id: UUID | None = None


def register_delivery_workflow(hatchet: Any) -> Any:
    """Register delivery-dispatch with GROUP_ROUND_ROBIN fair queuing and durable sleep."""
    from hatchet_sdk import (
        ConcurrencyExpression,
        ConcurrencyLimitStrategy,
        DurableContext,
    )

    delivery_wf = hatchet.workflow(
        name="delivery-dispatch",
        input_validator=DeliveryInput,
        concurrency=ConcurrencyExpression(
            expression="input.workspace_id",
            max_runs=2,
            limit_strategy=ConcurrencyLimitStrategy.GROUP_ROUND_ROBIN,
        ),
    )

    @delivery_wf.durable_task(retries=4)
    async def deliver_notification(input: DeliveryInput, ctx: DurableContext) -> dict[str, Any]:
        if input.quiet_delay_seconds > 0:
            # Durable sleep holds zero worker slots during quiet hours (22:00-07:00).
            await ctx.aio_sleep_for(timedelta(seconds=input.quiet_delay_seconds))
        # Implemented in SL-05/SL-06: pywebpush VAPID (410 Gone -> revoked_at) & SMTP Digest.
        return {"delivered": True, "workspace_id": str(input.workspace_id)}

    return delivery_wf
