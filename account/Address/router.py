from fastapi import APIRouter, Body,status,HTTPException,Depends
from account.Address.Schema import (AddressCreate,AddressOut, AddressUpdate, ShippingUpdate)
from account.Address.model import Shippingstatus
from account.Address.service import AddressService
from account.User.model import User
from account.dependencies.dep import get_current_user
from db.dependencies import SessionDep
from account.User.service import UserService
router=APIRouter()
@router.post("/create-address", response_model=AddressOut,status_code=status.HTTP_201_CREATED)
async def create_address(
    data: AddressCreate,
    session: SessionDep,
    user: User = Depends(get_current_user)
):
    return await AddressService.create_address(
        session,
        data,
        user.id
    )
@router.get("/get_all_address",response_model=list[AddressOut])
async def get_all_address(session:SessionDep,user:User=Depends(get_current_user)):
    return await AddressService.list_All_address(session,user.id)
@router.get("/get_user_address_by_address_id",response_model=AddressOut)
async def get_user_addres_by_addres_id(session:SessionDep,address_id:int,user:User=Depends(get_current_user)):
    return await AddressService.get_address_by_user_id(session,user.id,address_id)
@router.put("/updated-address/{id}")
async def updated_address(session:SessionDep,id:int,data:AddressUpdate,user_id:User=Depends(get_current_user)):
    return await AddressService.update_address_by_address_id(session,user_id.id,id,data)
@router.delete("/address-delete/{id}")
async def delete_addresses(session:SessionDep,id:int,user_id:User=Depends(get_current_user)):
    return await AddressService.delete_address(session,id,user_id.id)
@router.get("/shipping-status")
async def shipping_tracker(session:SessionDep,order_id:int,user_id:User=Depends(get_current_user)):
    return await AddressService.shipping_tracker(session,order_id,user_id.id)
@router.patch("/status/{order_id}")
async def shipping_status(session:SessionDep,data:ShippingUpdate,order_id:int,admin:User=Depends(UserService.required_admin)):
    return await  AddressService.update_shipping_addres(session,order_id,data.status)
