from fastapi import APIRouter, Depends
from account.User.model import User
from account.dependencies.dep import get_current_user
from account.payment.schema import PaymentOut
from db.dependencies import SessionDep
from account.payment.service import PaymentService
router=APIRouter()
@router.get("/{id}",response_model=PaymentOut)
async def get_payment(session:SessionDep,id:int,user_id:User=Depends(get_current_user)):
    return  await PaymentService.get_payment_by_ordr_id(session,id,user_id.id)
@router.get("/",response_model=list[PaymentOut])
async def get_payment_user_history(session:SessionDep,user_id:User=Depends(get_current_user)):
    return await PaymentService.get_payment_history(session,user_id.id)