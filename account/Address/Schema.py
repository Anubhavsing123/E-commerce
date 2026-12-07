from datetime import datetime
from enum import Enum

from pydantic import BaseModel

from account.Address.model import Shippingstatus
class Address(BaseModel):
    user_name:str
    address_line1:str
    address_line2:str | None=None
    state:str
    city:str
    zip_code:str
    phone_no:str
class AddressCreate(Address):
    pass
class AddressOut(Address):
    id:int
    user_id:int
    model_config={
        "from_attributes":True
    }
class AddressUpdate(Address):
            user_name:str | None=None
            address_line1:str |None=None
            address_line2:str | None=None
            state:str | None=None
            city:str | None=None
            zip_code:str |None=None
            phone_no:str | None=None
class AddressStatus(BaseModel):
      id:int
      user_id:int
      status:Shippingstatus
      update_at:datetime
      model_config={
            "from_attributes":True
      }

class Shippingstatus(str, Enum):
    pending = "pending"
    process = "process"
    shipped = "shipped"
    delivered = "delivered"
    cancelled = "cancelled"
class ShippingUpdate(BaseModel):
      status:Shippingstatus
      
