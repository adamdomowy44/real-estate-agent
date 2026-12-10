"""Listing attribute verification schema (1x/listing in full_scan mode, SL-03)."""

from typing import Literal

from pydantic import Field

from real_estate_agent.schemas.base import StrictModel


class VerifiedListingResult(StrictModel):
    """Structured extraction output validated by Instructor without OS/browser tools."""

    floor_info: str | None = None
    elevator_status: Literal["yes", "no", "unknown"] = Field(
        default="unknown",
        description="Elevator presence extracted from listing text (yes | no | unknown).",
    )
    street_display: str | None = None
    quality_flags: list[str] = Field(default_factory=list)
