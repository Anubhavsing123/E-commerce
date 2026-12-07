from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Boolean, DateTime
from account.Address.model import Shipping_address
from account.Cart.model import Cart
from account.payment.model import PaymentGateway
from db.base import Base
from datetime import datetime,timezone
from account.Refresh_token.model import Refresh_Token


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True
    )

    username: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    hass_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    is_admin: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True
    )

    create_at: Mapped[datetime] = mapped_column(
       DateTime(timezone=True),
    default=lambda: datetime.now(timezone.utc),
    nullable=False
    )
    update_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc),
                                                 onupdate=lambda :datetime.now(timezone.utc))
                                                

    refresh_tokens: Mapped[list["Refresh_Token"]] = relationship(
        "Refresh_Token",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    cart_items:Mapped[list["Cart"]]=relationship("Cart",back_populates="user",cascade="all, delete-orphan")
    address:Mapped[list["Shipping_address"]]=relationship("Shipping_address",back_populates="user",cascade="all, delete-orphan")
    payment:Mapped[list["PaymentGateway"]]=relationship("PaymentGateway",back_populates="user",cascade="all, delete-orphan")
    