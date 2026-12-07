from typing import Optional

from pydantic import BaseModel
from datetime import datetime

from account.Address.Schema import Address, AddressStatus


class ProductInfo(BaseModel):
    id: int                # was product_id
    title: str
    description: str
    model_config = {"from_attributes": True}


class OrderItemOut(BaseModel):
    id: int
    product: ProductInfo | None
    quantity: int          # was stock
    price: float
    model_config = {"from_attributes": True}


class orderOut(BaseModel):
    id: int
    user_id: int
    total_price: float
    status: str
    create_at: datetime

    shipping_status:Optional [AddressStatus]=None
    shipping_address: Address
    items: list[OrderItemOut]

    model_config = {"from_attributes": True}