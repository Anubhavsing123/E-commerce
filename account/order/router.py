from account.User.service import UserService
from account.dependencies.dep import get_current_user
from fastapi import APIRouter,Depends
from account.order.schema import orderOut
from account.order.service import all_order_place, cancelled_order, checkout, get_order_by_id, getuser_order
from account.payment.schema import PaymentCreate
from db.dependencies import SessionDep
from account.User.model import User

router=APIRouter()
@router.post("/checkout",response_model=orderOut)
async def checkout_service(session:SessionDep,payment_data:PaymentCreate,user:User=Depends(get_current_user)):
    return await checkout(
    session=session,
    user_id=user.id,
    payment_data=payment_data
)
@router.get("/order")
async def get_order(session:SessionDep,user:User=Depends(get_current_user)):
    return await getuser_order(session,user.id)
@router.get("/order_id/{order_id}",)
async def get_order_id(session:SessionDep,order_id:int,user:User=Depends(get_current_user)):
    return await  get_order_by_id(session,user.id,order_id)

@router.patch("/cancel/{id}",response_model=orderOut)
async def order_cancelled(session:SessionDep,id:int,user:User=Depends(get_current_user)):
    return await  cancelled_order(session,user.id,id)
@router.get("/admin/all",response_model=list[orderOut])
async def order_all_list(session:SessionDep,user:User=Depends(UserService.required_admin),shipping_status:str|None=None,user_id:int |None=None):
     return await  all_order_place(session=session,shipping_status=shipping_status,user_id=user_id)