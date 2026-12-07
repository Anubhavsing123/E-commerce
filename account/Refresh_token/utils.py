from datetime import datetime,timedelta,timezone
from decouple import config
from sqlalchemy import select
from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession
from account.User.model import User
from account.Refresh_token.model import Refresh_Token
from jose import jwt,ExpiredSignatureError,JWTError
import secrets

from fastapi import HTTPException

JWT_SECERT_KEY=config("JWT_SECERT_KEY")
JWT_ALGO=config("JWT_ALGO")
JWT_ACCESS_TOKEN_TIME_MIN=config("JWT_ACCESS_TOKEN_TIME_MIN")
JWT_REFRESH_TOKEN_TIME_DAY=config("JWT_REFRESH_TOKEN_TIME_DAY")
def access_token(data:dict,expire_date:timedelta=None):
    to_encode=data.copy()
    expire_date=datetime.now(timezone.utc)+(expire_date or timedelta(minutes=15))
    to_encode.update({"exp":expire_date})
    return jwt.encode(to_encode,JWT_SECERT_KEY,JWT_ALGO)
async def create_tokens(session: AsyncSession, user: User):
    access_tokens= access_token(data={"sub":str(user.id)})
    #print("============",type(access_tokens))
    refresh_token_value=secrets.token_urlsafe(16)
    expire_at=datetime.now(timezone.utc)+(timedelta(days=int(JWT_REFRESH_TOKEN_TIME_DAY)))
    refresh_token=Refresh_Token(
        user_id=user.id,
        token=refresh_token_value,
        expire_at=expire_at,

    )
    print("=======refresh_tokengenrated=====",refresh_token_value)
    session.add(refresh_token)
    await session.commit()
    return {
        "access_token":access_tokens,
        "refresh_token":refresh_token_value,
        "token_type":"bearer"
    }
def token_validate(token):
    try:
        payload=jwt.decode(token,
JWT_SECERT_KEY,algorithms=[JWT_ALGO])
        return payload
    except ExpiredSignatureError:
          raise HTTPException(status_code=401, detail="Token has expired")
    
    except JWTError:
          raise HTTPException(status_code=401, detail="Token has expired")
async def verfiy_refresh_token(session:AsyncSession,token:str):
     stmt=select(Refresh_Token).where(Refresh_Token.token==token)
     print("RefreshToken============",token)
     
     result= await session.scalars(stmt)
     db_rtoken=result.first()
     print(db_rtoken)
     if not db_rtoken:
       raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="missing access token",
                                                   headers={"WWW-Authenticate":"Bearer"})   
     if db_rtoken and not db_rtoken.revoked_token:
         expire_at=db_rtoken.expire_at
         if expire_at.tzinfo is None:
             expire_at=expire_at.replace(tzinfo=timezone.utc)
         if expire_at >datetime.now(timezone.utc):
          tmt=select(User).where(User.id==db_rtoken.user_id)
          user=await session.scalars(tmt)
          return user.first()
     
         

         
