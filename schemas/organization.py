from pydantic import BaseModel, Field
from datetime import datetime


class OrganizationResponse(BaseModel):
    id: int
    name: str
    slug: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UpdateOrganizationRequest(BaseModel):
    name: str | None = Field(None, max_length=255)
