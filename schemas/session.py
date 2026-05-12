from pydantic import BaseModel
from datetime import date, datetime
from models.session import SessionStatus


class SessionResponse(BaseModel):
    id: int
    organization_id: int
    tour_name: str
    location: str | None
    travel_date: date | None
    status: SessionStatus
    traveler_count: int = 0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UpdateSessionStatusRequest(BaseModel):
    status: SessionStatus


class SessionTravelerResponse(BaseModel):
    id: int
    traveler_id: int
    traveler_name: str | None
    traveler_email: str | None
    has_joined: bool

    class Config:
        from_attributes = True


class JoinSessionResponse(BaseModel):
    message: str
    session_id: int
