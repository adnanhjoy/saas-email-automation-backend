from sqlalchemy import String, ForeignKey, Date, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import date
from typing import TYPE_CHECKING, Optional

from db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from models.email import Email
    from models.session import SessionTraveler


class Traveler(Base, TimestampMixin):
    __tablename__ = "travelers"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email_id: Mapped[int] = mapped_column(ForeignKey("emails.id"), nullable=False)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), nullable=False)
    name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    tour_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    travel_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    booking_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_processed: Mapped[bool] = mapped_column(Boolean, default=False)

    email_rel: Mapped["Email"] = relationship("Email", back_populates="travelers")
    session_links: Mapped[list["SessionTraveler"]] = relationship("SessionTraveler", back_populates="traveler")
