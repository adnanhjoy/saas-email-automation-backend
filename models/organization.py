from sqlalchemy import String, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING

from db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from models.user import User
    from models.subscription import Subscription
    from models.email_account import EmailAccount
    from models.session import Session


class Organization(Base, TimestampMixin):
    __tablename__ = "organizations"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    users: Mapped[list["User"]] = relationship("User", back_populates="organization")
    subscription: Mapped["Subscription | None"] = relationship("Subscription", back_populates="organization", uselist=False)
    email_accounts: Mapped[list["EmailAccount"]] = relationship("EmailAccount", back_populates="organization")
    sessions: Mapped[list["Session"]] = relationship("Session", back_populates="organization")
