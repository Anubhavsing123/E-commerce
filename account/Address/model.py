from datetime import datetime, timezone
from enum import Enum as e

from sqlalchemy.orm import Mapped,mapped_column, relationship
from sqlalchemy import DateTime, Enum, String,ForeignKey,Integer

from db.base import Base
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from account.User.model import User
    from account.order.model import Order
class Shippingstatus(e):
    pending="pending"
    process="process"
    shipped="shipped"
    delivered="delivered"
    cancelled="cancelled"
class Shipping_address(Base):
    __tablename__="address"
    id:Mapped[int]=mapped_column(Integer,primary_key=True,autoincrement=True)
    address_line1:Mapped[str]=mapped_column(String(255),nullable=False)
    user_id:Mapped[int]=mapped_column(ForeignKey("user.id",ondelete="CASCADE"),nullable=False)
    address_line2:Mapped[str]=mapped_column(String(255),nullable=True)
    user_name:Mapped[str]=mapped_column(String(255),nullable=False)
    state:Mapped[list[str]]=mapped_column(String(255),nullable=False)
    city:Mapped[str]=mapped_column(String(255),nullable=False)
    zip_code:Mapped[str]=mapped_column(String(255),nullable=False)
    phone_no:Mapped[str]=mapped_column(String(255),nullable=False)
    user:Mapped["User"]=relationship("User",back_populates="address")
    order:Mapped[list["Order"]]=relationship("Order",back_populates="shipping_address", cascade="all, delete-orphan",lazy="selectin")
        
class ShippingTrack(Base):
    __tablename__="shippingtrack"
    id:Mapped[int]=mapped_column(primary_key=True,index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    order_id:Mapped[int]=mapped_column(ForeignKey("order.id",ondelete="CASCADE"),nullable=False)
    status:Mapped[Shippingstatus]=mapped_column(Enum(Shippingstatus),default=Shippingstatus.pending)
    orders:Mapped["Order"]=relationship("Order",back_populates="shipping_status")
    update_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc),
                                             onupdate=lambda :datetime.now(timezone.utc))
