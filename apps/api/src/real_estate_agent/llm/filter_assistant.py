"""Read-Only Filter Assistant schema (UC-03, BR-05, 0 RPM, SL-06).

``explanation_pl`` comes from a model that has read untrusted listing/user text, so it is
sanitised before it can reach the UI: control characters are removed, whitespace collapsed,
HTML escaped and the length capped (U-14).
"""

import html
import re
from decimal import Decimal

from pydantic import Field, field_validator

from real_estate_agent.schemas.base import StrictModel

_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
MAX_EXPLANATION_LEN = 500


def sanitize_explanation_pl(text: str) -> str:
    """Neutralise control characters and HTML, collapse whitespace, cap the length."""
    without_control = _CONTROL_CHARS.sub("", str(text))
    collapsed = " ".join(without_control.split())
    return html.escape(collapsed, quote=False)[:MAX_EXPLANATION_LEN]


class FilterProposalStrictModel(StrictModel):
    """Validated filter/criteria proposal returned for explicit 1-tap user apply (0 RPM)."""

    max_price_pln: Decimal | None = Field(default=None, gt=0)
    min_price_pln: Decimal | None = Field(default=None, gt=0)
    min_area_m2: Decimal | None = Field(default=None, gt=0)
    max_area_m2: Decimal | None = Field(default=None, gt=0)
    min_rooms: int | None = Field(default=None, ge=1, le=20)
    require_elevator: bool | None = None
    city_slugs: list[str] = Field(default_factory=list)
    district_norms: list[str] = Field(default_factory=list)
    street_norms: list[str] = Field(default_factory=list)
    explanation_pl: str = Field(min_length=1, max_length=MAX_EXPLANATION_LEN)

    @field_validator("explanation_pl")
    @classmethod
    def _sanitize_explanation(cls, value: str) -> str:
        return sanitize_explanation_pl(value)
