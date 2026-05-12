from sqlalchemy import String, Boolean, ForeignKey, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from typing import TYPE_CHECKING

from db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from models.email_account import EmailAccount
    from models.traveler import Traveler


class Email(Base, TimestampMixin):
    __tablename__ = "emails"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("email_accounts.id"), nullable=False)
    message_id: Mapped[str] = mapped_column(String(512), nullable=False)
    subject: Mapped[str | None] = mapped_column(String(512), nullable=True)
    sender: Mapped[str | None] = mapped_column(String(255), nullable=True)
    recipients: Mapped[str | None] = mapped_column(Text, nullable=True)
    body_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    body_html: Mapped[str | None] = mapped_column(Text, nullable=True)
    received_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    is_processed: Mapped[bool] = mapped_column(Boolean, default=False)
    is_booking: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    raw_data: Mapped[str | None] = mapped_column(Text, nullable=True)

    account: Mapped["EmailAccount"] = relationship("EmailAccount", back_populates="emails")
    travelers: Mapped[list["Traveler"]] = relationship("Traveler", back_populates="email")
