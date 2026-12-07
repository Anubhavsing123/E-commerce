from account.Refresh_token.model import Refresh_Token
from account.User.model import User
from sqlalchemy.ext.asyncio import AsyncSession
from account.User.schema import (PassChangeRequest, PasswordResetRequest, UserCreate,Userlogin,PasswordReset)
from sqlalchemy  import select
from fastapi import HTTPException,status,Depends
from account.User.utils import get_user_by_email, hash_pass, password_reset_email_token, password_reset_token_verify, verify_email_token_now,verify_pass,create_email_verfiy_token
from account.dependencies.dep import get_current_user
class UserService:
    async def create_user(session:AsyncSession,user:UserCreate):
        stmt=select(User).where(User.email==user.email)
        #print("=====",stmt)
        res= await session.scalars(stmt)
        if res.first():
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exist")
        new_user=User(
            email=user.email,
            username=user.username,
            hass_password=hash_pass(user.password),
            is_admin=False,
            
            

        )
        #print(new_user)
        session.add(new_user)
        await session.commit()
        await session.refresh(new_user)
        return new_user
    async def auth_user(session:AsyncSession,user_login:Userlogin):
        
        #print("______________",user_login.email)
        stmt=select(User).where(User.email==user_login.email)
        # print("+++++",stmt)
        
        res=await session.scalars(stmt)
        
        user=res.first()
        #print("+++++++++",user)
        if not user or not verify_pass(user_login.password,user.hass_password):
            #print("+++++++hello_user+++++",user)
            return None
        return user
    async def email_verify(user:User):
        token= await create_email_verfiy_token(user.id)
        link=f"http://localhost:8000/account/verfiy?token={token}"
        print("link...........",link)
        return {"msg":"link ......"}
    async def verfiy_email(session:AsyncSession,token:str):
         user_id=await verify_email_token_now(token,"email")
         #print("=====user_id===",type(user_id))
         if not user_id:
             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User_id not found")
         stmt= select(User).where(User.id==user_id)
         res =await session.scalars(stmt)
         user=res.first()
         #print(type(user))
         if not user:
             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="user not found")
         user.is_verified=True
         session.add(user)
         await session.commit()
         return {"msg":"email is verified"}
    async def change_password(session:AsyncSession,user:User,data:PassChangeRequest):
       if not verify_pass(data.oldpassword,user.hass_password):
           raise ValueError("password missmatch")
       user.hass_password=hash_pass(data.Newpassword)
       session.add(user)
       await session.commit()
       return user
    async def password_reset_email(session:AsyncSession,data:PasswordReset):
        #print("======",data)
        user=  await get_user_by_email(session,data.email)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="user not found")
        token= await password_reset_email_token(user.id)
        link=f"http://localhost:8000/account/verfiy?token={token}"
        print("link...........",link)
        return {"msg":"link ......"}
    async def password_reset_token_verification(session:AsyncSession,token:PasswordResetRequest):
        user_id=await password_reset_token_verify(token.token,"email")
        #print("=====user_id===",type(user_id))
        if not user_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User_id not found")
        stmt= select(User).where(User.id==user_id)
        res =await session.scalars(stmt)
        user=res.first()
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="user not found")
        user.hass_password=hash_pass(token.Newpassword)
        session.add(user)
        await session.commit()
        return {"msg":"password is reset"}
    async def required_admin(user:User=Depends(get_current_user)):
        if not  user.is_admin:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="user is not admin")
        return user
    async def revoked_token(session:AsyncSession,token:str):
        res= select(Refresh_Token).where(Refresh_Token.token==token)
        stmt= await session.scalars(res)
        result= stmt.first()
        if not result:
            raise HTTPException(status_code=status.HTTP_405_METHOD_NOT_ALLOWED)
        result.revoked_token=True
        await session.commit()
