from passlib.context import CryptContext
from account.User.model import User
from datetime import datetime,timezone,timedelta
from sqlalchemy import select
from decouple import config
from jose import jwt
from sqlalchemy.ext.asyncio import AsyncSession
from account.Refresh_token.utils import token_validate
JWT_SECERT_KEY=config("JWT_SECERT_KEY")
JWT_ALGO=config("JWT_ALGO")
EMAIL_VERIFY_TOKEN=config("EMAIL_VERIFY_TOKEN_MIN")
pwd=CryptContext(schemes=["bcrypt_sha256"],deprecated="auto")
def hash_pass(password:str):
    return pwd.hash(password)
def verify_pass(password,hash_password):
    return pwd.verify(password,hash_password)
async def create_email_verfiy_token(user_id:int):
    expire=datetime.now(timezone.utc)+timedelta(hours=float(EMAIL_VERIFY_TOKEN))
    to_encode={"sub":str(user_id),"verify":"email","exp":expire}
    return jwt.encode(to_encode,JWT_SECERT_KEY,JWT_ALGO)
async def verify_email_token_now(token:str,token_type:str):
    payload=token_validate(token)
    print(payload)
    print("======payloadsub======",int(payload.get("sub")))
    if not payload or payload.get("verify")!=token_type:
        return None
    
    return int(payload.get("sub"))
async def get_user_by_email(session:AsyncSession,email:str):
    user_email=select(User).where(User.email==email)
    result =await session.scalars(user_email)
    return result.first()
async def password_reset_email_token(user_id):
    expire=datetime.now(timezone.utc)+timedelta(minutes=float(EMAIL_VERIFY_TOKEN))
    to_encode={"sub":str(user_id),"type":"email","exp":expire}
    return jwt.encode(to_encode,JWT_SECERT_KEY,JWT_ALGO)
async def password_reset_token_verify(token:str,token_type:str):
    payload=token_validate(token)
    print(payload)
    print("====typeof paload====",type(payload))
    print("=====payloadofreset=====",int(payload.get("sub")))
    if not payload or payload.get("type")!=token_type:
        return None
    return int(payload.get("sub"))