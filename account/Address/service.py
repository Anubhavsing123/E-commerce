from account.Address.model import  Shipping_address, ShippingTrack, Shippingstatus
from account.Address.Schema import (AddressCreate,AddressOut, AddressUpdate, ShippingUpdate)
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy  import select
from fastapi import HTTPException,status

from account.order.model import Order
class AddressService:
    async def create_address(session:AsyncSession,data:AddressCreate,user_id:int):
        address= Shipping_address(user_id=user_id,**data.model_dump())
        session.add(address)
        await session.commit()
        await session.refresh(address)
        return address
    async def list_All_address(session:AsyncSession,user_id:int):
        stmt= select(Shipping_address).where(Shipping_address.user_id==user_id)
        res= await session.execute(stmt)
        return res.scalars().all()
    async def get_address_by_user_id(session:AsyncSession,user_id:int,address_id:int)->AddressOut:
        stmt=select(Shipping_address).where(Shipping_address.user_id==user_id,Shipping_address.id==address_id)
        res= await session.execute(stmt)
        address= res.scalars().first()
        if not address or address.user_id!=user_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="not exists")
        return address
    async def update_address_by_address_id(session:AsyncSession,user_id:int,id:int,data:AddressUpdate)->AddressOut:
        address= await session.get(Shipping_address,id)
        if not address or address.user_id!=user_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="not exists")
        for key,value in data.model_dump(exclude_unset=True).items():
             setattr(address,key,value)
        await session.commit()
        await session.refresh(address)
        return address
    async def delete_address(session:AsyncSession,id:int,user_id:int):
         address= await session.get(Shipping_address,id)
         if not address or address.user_id!=user_id:
              raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="not exists")
         await session.delete(address)
         await session.commit()
         return {"msg":"Address Delete!"}
    async def shipping_tracker(session:AsyncSession,order_id:int,user_id:int):
         stmt=select(Order).where(Order.user_id==user_id,Order.id==order_id)
         res= await session.execute(stmt)
         order= res.scalar_one_or_none()
         if not order:
              raise HTTPException (status_code=status.HTTP_400_BAD_REQUEST,detail="order not exits")
         tracker=select(ShippingTrack).where(ShippingTrack.order_id==order_id)
         res=await session.execute(tracker)
         result= res.scalar_one_or_none()
         if not result:
               raise HTTPException (status_code=status.HTTP_400_BAD_REQUEST,detail="order not exits")
         return result
    async def update_shipping_addres(session:AsyncSession,order_id:int,new_status:ShippingUpdate):
         stmt=select(ShippingTrack).where(ShippingTrack.order_id==order_id)
         stat= await session.execute(stmt)
         shipping_status= stat.scalar_one_or_none()
         print("======",type(shipping_status)," ",shipping_status.status)
        
         if not shipping_status:
              raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="not found")
         shipping_status.status=new_status
         await session.commit()
         await session.refresh(shipping_status)
         return shipping_status
    
         

             
    