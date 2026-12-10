"""City-level ingestion and global scheduler Hatchet workflows (SL-03 / SL-05)."""

from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field

from real_estate_agent.config import settings
from real_estate_agent.schemas.base import StrictModel
from real_estate_agent.workflows.hatchet_client import GLOBAL_RPM_KEY


class CityScanInput(StrictModel):
    """Typed payload for city-level portal scraping (never per-street)."""

    city_slug: str = Field(min_length=1, max_length=120)
    property_type: str = Field(min_length=1, max_length=60)
    requested_by_workspace_id: UUID | None = None
    trace_id: UUID | None = None
    mode: Literal["full_scan", "preview", "pre_sweep"] = "full_scan"


def register_ingest_workflows(hatchet: Any) -> tuple[Any, Any]:
    """Register city-ingest (CANCEL_NEWEST, <=15 RPM) and global-ingest-scheduler."""
    from hatchet_sdk import (
        ConcurrencyExpression,
        ConcurrencyLimitStrategy,
        Context,
        RateLimit,
    )

    city_ingest_wf = hatchet.workflow(
        name="city-ingest",
        input_validator=CityScanInput,
        on_events=[f"{settings.hatchet_app_prefix}:scan:city:requested"],
        concurrency=ConcurrencyExpression(
            expression="input.city_slug + ':' + input.property_type",
            max_runs=1,
            limit_strategy=ConcurrencyLimitStrategy.CANCEL_NEWEST,
        ),
    )

    @city_ingest_wf.task(
        retries=3,
        rate_limits=[RateLimit(static_key=GLOBAL_RPM_KEY, units=1)],
    )
    async def collect_city_portals(input: CityScanInput, ctx: Context) -> dict[str, Any]:
        # Implemented in SL-03: 7-portal scraper + TERYT street_norm + BR-06 refund on 0/7.
        return {
            "city_slug": input.city_slug,
            "property_type": input.property_type,
            "portals_ok": 0,
            "new_candidates": [],
        }

    @city_ingest_wf.task(parents=[collect_city_portals], retries=2)
    async def verify_and_match(input: CityScanInput, ctx: Context) -> dict[str, Any]:
        collected = ctx.task_output(collect_city_portals)
        # Diagnostic modes (BR-07, ROL-01): skip LLM verification and notifications completely.
        if input.mode in ("preview", "pre_sweep"):
            return {
                "mode": input.mode,
                "candidates_count": len(collected["new_candidates"]),
                "llm_calls": 0,
            }
        if not collected["new_candidates"]:
            return {"matched_workspaces": [], "llm_calls": 0}
        # Implemented in SL-03/SL-05: Instructor + LiteLLM, PG upsert, Inverted Filter Matcher, SSE.
        return {"matched_workspaces": [], "llm_calls": len(collected["new_candidates"])}

    global_scheduler_wf = hatchet.workflow(
        name="global-ingest-scheduler",
        on_crons=["*/15 * * * *"],
    )

    @global_scheduler_wf.task(retries=1)
    async def dispatch_due_cities(input: BaseModel, ctx: Context) -> dict[str, Any]:
        # Implemented in SL-03: R8 quiet-window guard (0 RPM) + Hot/Warm/Cold city fan-out.
        return {"dispatched": 0, "skipped_r8": False}

    return city_ingest_wf, global_scheduler_wf
