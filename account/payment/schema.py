from pydantic import BaseModel, Field
from typing import Literal

from account.payment.model import PaymentGateways
class PaymentCreate(BaseModel):
    amount:int
    address_id:int
    gateway:Literal["mock","paypal"]=Field(default="mock")
    simulate_success: bool | None=None
    cart_item_ids: list[int] = Field(min_length=1) 
class PaymentOut(BaseModel):
        id:int
        status:str
        amount:int
        is_paid:bool
        payment_gate:PaymentGateways
      
        model_config={
              "from_attributes":True
        }