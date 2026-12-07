from fastapi import APIRouter, Depends,status
from account.Cart.schema import CartItemOut,CartItemCreate
from account.Cart.service import CartService
from account.User.model import User
from account.dependencies.dep import get_current_user
from db.dependencies import SessionDep
from typing import Union
router=APIRouter(prefix="/api/cart",tags=["Cart"])
@router.post("/create-product")
async def create_cart(session:SessionDep,data:CartItemCreate,user:User=Depends(get_current_user)):
    return await CartService.create_cart(user.id,data,session)
@router.get("/get")
async def get_cart(session:SessionDep,user:User=Depends(get_current_user)):
    return await CartService.list_cart_user(session,user.id)
@router.patch("/update-cart/{flag}",response_model=Union[CartItemOut,dict])
async def update_cart(session:SessionDep,product_id:int,user_id:int,flag:int):
    return await CartService.cart_item(session,product_id,user_id,flag)
@router.delete("/delete-cart/{cart_item_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_cart(session:SessionDep,cart_item_id:int,user:User=Depends(get_current_user)):
    return await CartService.delete_cart_item(session,cart_item_id)
