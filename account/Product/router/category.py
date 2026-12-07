from account.Product.service import Service
from account.Product.schema import *
from fastapi import APIRouter,Depends,HTTPException
from account.User.model import User
from account.dependencies.dep import get_current_user
from db.dependencies import SessionDep
router=APIRouter(prefix="/api/category",tags=["Category"])
@router.post("/post",response_model=CategoryOut)
async def category_create(session:SessionDep,cat:CategoryCreate,admin:User=Depends(get_current_user)):
    return await Service.create_Category(session,cat)
@router.post("/get",response_model=list[CategoryOut])
async def category_create(session:SessionDep):
    return await Service.fetch_category(session)
@router.delete("/delete")
async def category_delete(session:SessionDep,id:CategoryDelete,admin:User=Depends(get_current_user)):
    return await Service.delete_category(session,id)
