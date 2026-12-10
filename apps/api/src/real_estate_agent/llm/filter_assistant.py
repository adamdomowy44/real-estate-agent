"""Read-Only Filter Assistant schema (UC-03, BR-05, 0 RPM, SL-06)."""

from decimal import Decimal

from pydantic import Field

from real_estate_agent.schemas.base import StrictModel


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
    explanation_pl: str = Field(min_length=1, max_length=500)
