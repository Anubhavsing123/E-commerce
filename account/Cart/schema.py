
from pydantic import BaseModel
class CartItem(BaseModel):
    product_id:int
    quantity:int
class CartItemCreate(CartItem):
   pass
class CartItemOut(BaseModel):
    id:int
    product_id:int
    user_id:int
    title:str
    quantity:int
    price:float
    total:float
    model_config={
        "from_attributes":True
    }
class CartSummary(BaseModel):
    item:list[CartItemOut]
    total_stock:int
    total_price:float