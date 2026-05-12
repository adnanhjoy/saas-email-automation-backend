from pydantic import BaseModel
from datetime import date, datetime


class TravelerResponse(BaseModel):
    id: int
    email_id: int
    organization_id: int
    name: str | None
    email: str | None
    tour_name: str | None
    location: str | None
    travel_date: date | None
    booking_id: str | None
    is_processed: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
