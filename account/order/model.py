from datetime import datetime, timezone

from sqlalchemy.orm import Mapped,mapped_column,relationship
from sqlalchemy import DateTime, Float, String,Integer,ForeignKey,Enum,func
import enum

from account.Address.model import ShippingTrack
from db.base import Base
from typing import TYPE_CHECKING, Optional
from account.Product.model import Product
if TYPE_CHECKING:
    from account.Address.model import Shipping_address,Shippingstatus
    from account.payment.model import PaymentGateway
class OrderStatus(str,enum.Enum):
    pending="pending"
    confrimed="confrimed"
    failed="Failed"
    cancelled="Cancelled"
class Order(Base):
    __tablename__="order"
    items:Mapped[list["Order"]]=relationship("OrderItem",back_populates="order",cascade="all, delete-orphan")
    id:Mapped[int]=mapped_column(primary_key=True,index=True)
    user_id:Mapped[int]=mapped_column(ForeignKey("user.id",ondelete="CASCADE"),nullable=False)
    total_price:Mapped[float]=mapped_column(Float,nullable=False)
    status:Mapped[OrderStatus]=mapped_column(Enum(OrderStatus),default=OrderStatus.pending,nullable=False)
    create_at: Mapped[datetime] = mapped_column(
           DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
        )
    address_id:Mapped[int]=mapped_column(ForeignKey("address.id"),nullable=False)
    payment:Mapped[Optional["PaymentGateway"]]=relationship(back_populates="order",uselist=False,cascade="all, delete-orphan")
    shipping_status:Mapped["ShippingTrack"]=relationship("ShippingTrack",back_populates="orders")
    shipping_address:Mapped["Shipping_address"]=relationship("Shipping_address",back_populates="order"
                                                           )
class OrderItem(Base):
    __tablename__="order_item"
    id:Mapped[int]=mapped_column(primary_key=True,index=True)
    order_id:Mapped[int]=mapped_column(ForeignKey("order.id",ondelete="CASCADE"),nullable=False)
    product_id:Mapped[int]=mapped_column(ForeignKey("Product.id"),nullable=False)
    quantity:Mapped[int]=mapped_column(Integer,nullable=False)
    price:Mapped[float]=mapped_column(Float,nullable=False)
    order:Mapped["Order"]=relationship("Order",back_populates="items")
    product:Mapped[Optional["Product"]]=relationship("Product",lazy="selectin")
