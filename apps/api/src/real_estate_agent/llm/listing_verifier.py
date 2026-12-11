"""Listing attribute verification schema (1x/listing in full_scan mode, SL-03)."""

from typing import Literal

from pydantic import Field, field_validator

from real_estate_agent.schemas.base import StrictModel

# Any other value is either provider noise or an attempt to smuggle instructions into the
# rendered UI, so unknown flags are dropped (sanitize) or rejected (schema validation).
QUALITY_FLAGS = frozenset(
    {
        "verified",
        "missing_price",
        "missing_area",
        "suspicious_price",
        "duplicate_source",
        "low_confidence",
        "injection_suspected",
    }
)


def sanitize_quality_flags(flags: list[str] | None) -> list[str]:
    """Return only allow-listed flags, in stable order, capped at one occurrence each."""
    if not flags:
        return []
    allowed = [str(flag).strip().lower() for flag in flags]
    return [flag for flag in sorted(set(allowed)) if flag in QUALITY_FLAGS]


class VerifiedListingResult(StrictModel):
    """Structured extraction output validated by Instructor without OS/browser tools."""

    floor_info: str | None = None
    elevator_status: Literal["yes", "no", "unknown"] = Field(
        default="unknown",
        description="Elevator presence extracted from listing text (yes | no | unknown).",
    )
    street_display: str | None = None
    quality_flags: list[str] = Field(default_factory=list)

    @field_validator("quality_flags")
    @classmethod
    def _validate_quality_flags(cls, value: list[str]) -> list[str]:
        unknown = sorted({flag for flag in value if flag not in QUALITY_FLAGS})
        if unknown:
            raise ValueError(f"quality_flags not in allowlist: {unknown}")
        return sanitize_quality_flags(value)
