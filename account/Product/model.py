from sqlalchemy.orm import mapped_column, Mapped, relationship
from sqlalchemy import Integer, String, Float, Table, Column, ForeignKey

from db.base import Base
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from account.Cart.model import Cart

product_table = Table(
    "Products",
    Base.metadata,
    Column("product_id", ForeignKey("Product.id", ondelete="CASCADE"), primary_key=True),
    Column("category_id", ForeignKey("Category.id", ondelete="CASCADE"), primary_key=True)
)

class Product(Base):
    __tablename__ = "Product"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(500), nullable=False, unique=True)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    stock: Mapped[float] = mapped_column(Float, default=0)
    image_url: Mapped[str] = mapped_column(String(255), nullable=True)
    category: Mapped[list["Category"]] = relationship(
        secondary=product_table,
        back_populates="pro",
        
    )
    cart_items:Mapped[list["Cart"]]=relationship("Cart",back_populates="product")

class Category(Base):
    __tablename__ = "Category"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=True, unique=True)
    pro: Mapped[list["Product"]] = relationship(
        secondary=product_table,
        back_populates="category",
        
    )