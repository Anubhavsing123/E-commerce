from sqlalchemy.orm import Mapped,mapped_column,relationship
from sqlalchemy import Integer,ForeignKey,Float

from db.base import Base
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from account.Product.model import Product
    from account.User.model import User
class Cart(Base):
    __tablename__="cart_item"
    id:Mapped[int]=mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id:Mapped[int]=mapped_column(ForeignKey("user.id",ondelete="CASCADE"),nullable=False)
    product_id:Mapped[int|None]=mapped_column(ForeignKey("Product.id",ondelete="SET NULL"),nullable=True)
    quantity:Mapped[int]=mapped_column(Integer,default=1)
    price:Mapped[float]=mapped_column(Float,nullable=False)
    user:Mapped["User"]=relationship("User",back_populates="cart_items")
    product:Mapped["Product"]=relationship("Product",back_populates="cart_items")

