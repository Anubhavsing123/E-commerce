from fastapi import HTTPException,status,Request
from db.dependencies  import SessionDep
from account.User.model import User
from sqlalchemy import select
from account.Refresh_token.utils import token_validate
async def get_current_user(session:SessionDep,request:Request):
    token=request.cookies.get("access_to")
    print("token=====",token)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="missing access token",
                            headers={"WWW-Authenticate":"Bearer"})
    payload=token_validate(token)
    if not payload:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Invalid credtials")
    user_id=payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="missing access token",
                                    headers={"WWW-Authenticate":"Bearer"})
    stmt=select(User).where(User.id==user_id)
    result=await  session.scalars(stmt)
    res=result.first()
    print("res============",res)
    if not res:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="missing access token",
                                            headers={"WWW-Authenticate":"Bearer"})
    return res
