from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class StrictModel(BaseModel):
    """Base schema forbidding unknown fields and trimming outer whitespace."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class AuditFields(BaseModel):
    """Metadata fields populated automatically by CRUDRouter."""

    id: UUID
    created_at: datetime
    updated_at: datetime
