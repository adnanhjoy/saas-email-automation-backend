from sqlalchemy import String, Enum as SAEnum, Boolean, ForeignKey, Date, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import date
from typing import TYPE_CHECKING
import enum

from db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from models.organization import Organization
    from models.traveler import Traveler


class SessionStatus(str, enum.Enum):
    HOLD = "hold"
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Session(Base, TimestampMixin):
    __tablename__ = "sessions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), nullable=False)
    tour_name: Mapped[str] = mapped_column(String(255), nullable=False)
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    travel_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[SessionStatus] = mapped_column(SAEnum(SessionStatus), default=SessionStatus.HOLD)
    created_by: Mapped[int] = mapped_column(Integer, nullable=False)

    organization: Mapped["Organization"] = relationship("Organization", back_populates="sessions")
    traveler_links: Mapped[list["SessionTraveler"]] = relationship("SessionTraveler", back_populates="session")


class SessionTraveler(Base, TimestampMixin):
    __tablename__ = "session_travelers"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("sessions.id"), nullable=False)
    traveler_id: Mapped[int] = mapped_column(ForeignKey("travelers.id"), nullable=False)
    join_token: Mapped[str | None] = mapped_column(String(512), nullable=True)
    has_joined: Mapped[bool] = mapped_column(Boolean, default=False)

    session: Mapped["Session"] = relationship("Session", back_populates="traveler_links")
    traveler: Mapped["Traveler"] = relationship("Traveler", back_populates="session_links")
