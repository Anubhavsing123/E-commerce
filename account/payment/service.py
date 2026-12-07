import uuid 
import random
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from account.payment.model import PaymentGateway,PaymentGateways,PaymentStatus
from account.payment.schema import PaymentCreate
from account.Address.model import Shipping_address
from fastapi import HTTPException,status

from account.payment.utilis import generate_mock_id
class PaymentService:
    async def create_payment(session:AsyncSession,data:PaymentCreate,user_id:int,order_id:int)->PaymentGateway:
      
        gateway=PaymentGateways(data.gateway)
        if gateway=="mock":
            is_done=data.simulate_success
            status=PaymentStatus.success if is_done else PaymentStatus.failed
            pg_order_id,pg_gateway_id,pg_sing=generate_mock_id()
        elif gateway==PaymentGateways.razorpay:
            pass
        else:
            HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Invalid payment")
        payment=PaymentGateway(
            order_id=order_id,
            user_id=user_id,
            amount=data.amount,
            status=status,
            is_paid=(status==PaymentStatus.success) ,
            payment_gate=gateway,
            pg_order_id=  pg_order_id,
            pg_payment_id=pg_gateway_id,
            pg_sing=pg_sing
        )
        session.add(payment)
       
       
        return payment
    async def get_payment_by_ordr_id(session:AsyncSession,order_id:int,user_id:int):
        stmt=select(PaymentGateway).where(PaymentGateway.order_id==order_id)
        res= await session.execute(stmt)
        print(type(res))
        result= res.scalar_one_or_none()
        if not result:
            raise HTTPException(status_code=status.HTTP_402_PAYMENT_REQUIRED,detail="make the payment")
        return result
    async def get_payment_history(session:AsyncSession,user_id:int):
        stmt=select(PaymentGateway).where(PaymentGateway.user_id==user_id)
        res=await session.execute(stmt)
        result=res.scalars().all()
        for i in result:
            print(i.status)
        return result