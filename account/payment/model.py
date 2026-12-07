from datetime import datetime, timezone

from sqlalchemy.orm import Mapped,mapped_column, relationship
from sqlalchemy import Boolean, DateTime, Float, String,Integer,ForeignKey,Enum


from db.base import Base
from typing import TYPE_CHECKING

from enum import Enum as e
if TYPE_CHECKING:
    from account.User.model import User
    from account.order.model import Order
    from account.Product.model import Product
class PaymentStatus(str,e):
    pending="pending"
    success="success"
    failed="failed"
    cancelled="cancelled"
class PaymentGateways(str,e):
    mock="mock"
    razorpay="razorpay"
    payu="payu"
class PaymentGateway(Base):
    __tablename__="payments"
    id:Mapped[int]=mapped_column(Integer,primary_key=True,index=True)
    order_id:Mapped[int]=mapped_column(ForeignKey("order.id",ondelete="CASCADE"),unique=True,nullable=False)
    user_id:Mapped[int]=mapped_column(ForeignKey("user.id",ondelete="CASCADE"),nullable=False)
    amount:Mapped[float]=mapped_column(Float,nullable=False)
    status:Mapped[PaymentStatus]=mapped_column(Enum(PaymentStatus),default=PaymentStatus.pending,nullable=False)
    payment_gate:Mapped[PaymentGateways]=mapped_column(Enum(PaymentGateways),default=PaymentGateways.mock,nullable=False)
    is_paid:Mapped[bool]=mapped_column(Boolean,default=False)
    pg_order_id:Mapped[str | None]=mapped_column(String(255),nullable=True)
    pg_payment_id:Mapped[str | None]=mapped_column(String(255),nullable=True)
    pg_sing:Mapped[str |None]=mapped_column(String(255),nullable=True)
    create_at: Mapped[datetime] = mapped_column(
           DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
        )
    update_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc),
                                                 onupdate=lambda :datetime.now(timezone.utc))
    user:Mapped[list["User"]]=relationship("User",back_populates="payment")
    order:Mapped["Order"]=relationship("Order",back_populates="payment")
                                                


