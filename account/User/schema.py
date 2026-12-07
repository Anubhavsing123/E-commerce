from pydantic import Field,BaseModel,EmailStr,ConfigDict, field_validator
from datetime import datetime
import base64
def decode_b64(value: str) -> str:
    try:
        return base64.b64decode(value, validate=True).decode("utf-8")
    except Exception:
        raise ValueError("Invalid password encoding")


def check_strength(value: str) -> str:
    if value.lower() == value or value.upper() == value:
        raise ValueError("Password must have upper and lower case letters")
    if not any(ch.isdigit() for ch in value):
        raise ValueError("Password must contain a digit")
    return value

class UserBase(BaseModel):
    username:str=Field(...,min_length=8,max_length=25)
    email:EmailStr=Field(...,description="Unique Email should be there")
   
class UserCreate(UserBase):
    password:str=Field(...,description="Provide Strong Password ....")

    @field_validator("password", mode="before")
    @classmethod
    def decode_password(cls, value):
        return decode_b64(value)

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str):
        return check_strength(value)

class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True,extra="ignore")

    id: int
    is_admin: bool
    is_active: bool
    is_verified: bool
    create_at: datetime
   
    is_admin:bool


class Userlogin(BaseModel):
    email:EmailStr=Field(...,description="Unique Email should be there")
    password:str=Field(...,description="Provide Strong Password ....")

class PassChangeRequest(BaseModel):
    oldpassword:str=Field(...,description="Provide Strong Password ....")
    Newpassword:str=Field(...,min_length=8,description="Provide Strong NewPassword ....")
    @field_validator("Newpassword")
    def validate_password(cls,value:str):
        if value.lower()==value or value.upper()==value:
            raise ValueError("Password have both upper and lower")
        elif not any(ch.isdigit() for ch in value):
            raise ValueError("passwrdmust contain th digits")
        return value
class PasswordReset(BaseModel):
        email:EmailStr
class PasswordResetRequest(BaseModel):
        token:str
        Newpassword:str=Field(...,min_length=8,description="Provide Strong NewPassword ....")
        @field_validator("Newpassword")
        
        def validate_password(cls,value:str):
                if value.lower()==value or value.upper()==value:
                    raise ValueError("Password have both upper and lower")
                elif not any(ch.isdigit for ch in value):
                    raise ValueError("passwrdmust contain th digits")
                return value