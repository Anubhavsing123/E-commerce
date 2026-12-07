from datetime import datetime,timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship


from db.base import Base
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from account.User.model import User

class Refresh_Token(Base):
    __tablename__ = "token"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False
    )

    token: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        unique=True
    )

    expire_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    revoked_token: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    create_at: Mapped[datetime] = mapped_column(
    DateTime(timezone=True),
    default=lambda: datetime.now(timezone.utc),
    nullable=False
)

    user: Mapped["User"] = relationship(
        "User",
        back_populates="refresh_tokens"
    )