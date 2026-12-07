from fastapi import APIRouter,HTTPException,status
from account.User.schema import PassChangeRequest, PasswordReset, PasswordResetRequest, UserCreate,UserResponse,Userlogin
from db.dependencies import SessionDep
from fastapi.responses import JSONResponse
from account.User.service import UserService
from account.Refresh_token.utils import create_tokens, verfiy_refresh_token
from account.dependencies.dep import get_current_user
from fastapi import Depends,Request
import json
from account.User.model import User
router=APIRouter()
@router.post("/create_user",response_model=UserResponse)
async def user_create_request(session:SessionDep,user:UserCreate):
    return await UserService.create_user(session,user)
@router.post("/login")
async def user_auth(session:SessionDep,user_login:Userlogin):
   user= await UserService.auth_user(session=session,user_login=user_login)
   print("========",user)
   if not user:
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Invalid credencials")
   token= await create_tokens(session,user)
   print("================",token)
   #print("=======================tokenvalue===================",token.values())
   response=JSONResponse({"msg":"Login sucess"},status_code=200)
   response.set_cookie(
      key="access_to",
      value=token["access_token"],
      httponly=True,
      secure=True,
      max_age=60*60*24*1,
      samesite="lax",
      partitioned=False

   )
     # Refresh token
   response.set_cookie(
        key="refresh_token",
        value=token["refresh_token"],
        httponly=True,
        secure=True,
        max_age=60 * 60 * 24 * 7,
        samesite="lax"
    )
   
   return response
@router.get("/get",response_model=UserResponse)
async def me(user:
             User=Depends(get_current_user)):
   return user
@router.post("/refresh_token")
async def refresh_token(session:SessionDep,request:Request):
   token=request.cookies.get("refresh_token")
   print(token)
   if not token:
      raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="token is not valid")
   user=await  verfiy_refresh_token(session,token)
   print("========user=======",user)
   if not user:
      raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
   token= await create_tokens(session,user)
   response=JSONResponse(content={"msg":"Token refreshed succesfull"})
   response.set_cookie(
         key="access_to",
         value=token["access_token"],
         httponly=True,
         
         max_age=60*60*24*1,
         samesite="lax",
      
   
      )
   response.set_cookie(
      key="refresh_token_value",
      value=token["refresh_token"],
      httponly=True,
      
      max_age=60*60*24*7,
      samesite="lax"
   )
   return response
@router.post("/email-send")
async def send_verification_email(user:User=Depends(get_current_user)):
   return await UserService.email_verify(user)
@router.get("/verify-email")
async def verify_email_token_up(session:SessionDep,token:str):
   return await UserService.verfiy_email(session,token)
@router.post("/change-password")
async def change_password_endpoint(session:SessionDep,data:PassChangeRequest,user:User=Depends(get_current_user)):
   user=await UserService.change_password(session,user,data)
   return {"user":user}
@router.post("/rest-password")
async def password_reset_email_token_genration(session:SessionDep,data:PasswordReset):
   return await UserService.password_reset_email(session,data)
@router.post("/verify-rest-password")
async def verfiy_reset_password_token(session:SessionDep,token:PasswordResetRequest):
   return await UserService.password_reset_token_verification(session,token)
@router.get("/user")
async def admin(user:User=Depends(UserService.required_admin)):
   print("===========typeof user",type(user))
   return user
@router.post("/logout")
async def logout(session:SessionDep,request:Request,user:User=Depends(get_current_user)):
   token=request.cookies.get("refresh_token")
   if token:
      await UserService.revoked_token(session,token)
      response=JSONResponse(content={"detail":"logout !....."})
      response.delete_cookie(
key="access_to",       
    )
      response.delete_cookie(
         key="refresh_token_value"
       
    )
      print("res===============",response)
      return response