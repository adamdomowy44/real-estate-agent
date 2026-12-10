"""Scheduled portal availability probe workflow for /admin monitoring (SL-03 / SL-07)."""

from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from real_estate_agent.schemas.base import StrictModel


class PortalHealthInput(StrictModel):
    """Optional subset of portal slugs to probe (empty list probes all 7 portals)."""

    portal_slugs: list[str] = Field(default_factory=list)
    trace_id: UUID | None = None


def register_health_workflow(hatchet: Any) -> Any:
    """Register scheduled portal-health-probe workflow."""
    from hatchet_sdk import Context

    portal_health_wf = hatchet.workflow(
        name="portal-health-probe",
        on_crons=["0 * * * *"],
    )

    @portal_health_wf.task(retries=1)
    async def probe_portals(input: BaseModel, ctx: Context) -> dict[str, Any]:
        # Implemented in SL-03/SL-07: 7 parallel probes -> portal_health_checks table.
        return {"probed": 0, "healthy": 0}

    return portal_health_wf
