from decimal import Decimal
from enum import StrEnum

from pydantic import Field

from .base import AuditFields, StrictModel


class ItemStatus(StrEnum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class ItemCreate(StrictModel):
    slug: str = Field(
        pattern=r"^[a-z0-9-]{3,40}$",
        description="URL-safe unique identifier",
        examples=["tabler-starter-kit"],
    )
    title: str = Field(
        min_length=2,
        max_length=120,
        # PostgreSQL text columns reject NUL bytes; fail with 422 instead of a 500.
        pattern=r"^[^\x00]+$",
        description="Public display title",
        examples=["Tabler Starter Kit"],
    )
    summary: str | None = Field(
        default=None,
        max_length=500,
        pattern=r"^[^\x00]*$",
        description="Optional short description shown in cards and tables",
        examples=["Contract-first public web app scaffold"],
    )
    price: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2,
        description="Unit price in default currency",
        examples=["99.00"],
    )
    status: ItemStatus = Field(
        default=ItemStatus.PUBLISHED,
        description="Publication lifecycle state",
    )
    featured: bool = Field(
        default=False,
        description="Highlight on the public landing page",
    )


class ItemPatch(StrictModel):
    slug: str | None = Field(default=None, pattern=r"^[a-z0-9-]{3,40}$")
    title: str | None = Field(default=None, min_length=2, max_length=120, pattern=r"^[^\x00]+$")
    summary: str | None = Field(default=None, max_length=500, pattern=r"^[^\x00]*$")
    price: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    status: ItemStatus | None = None
    featured: bool | None = None


class ItemResponse(ItemCreate, AuditFields):
    pass
