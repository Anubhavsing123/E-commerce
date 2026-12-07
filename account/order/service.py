from fastapi import HTTPException,status
from decimal import ROUND_HALF_UP, Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from account.Cart.model import Cart
from account.Product.model import Product
from account.Address.model import Shipping_address, ShippingTrack, Shippingstatus
from account.order.model import Order,OrderItem,OrderStatus
from account.payment.schema import PaymentCreate
from account.payment.service import PaymentService
async def checkout(session:AsyncSession,user_id:int,payment_data:PaymentCreate,simulate_access:bool=True)->Order:
    #with_for_update is used to prevent the race contidions
    print("CHECKOUT USER ID =", user_id)
    ids = set(payment_data.cart_item_ids)

    stmt=(select(Cart).where(Cart.user_id==user_id,Cart.id.in_(ids)).options(selectinload(Cart.product)).with_for_update())
    result= await session.execute(stmt)
    cart_item=result.scalars().all()
    
    print("====Cart",cart_item)
    print("CHECKOUT USER ID =", user_id)
    rows = (await session.execute(select(Cart))).scalars().all()
    print("ALL CART ROWS =", [(c.id, c.user_id, c.product_id, c.quantity) for c in rows])
    print("MY CART =", [(c.id, c.product_id) for c in cart_item])
    if not cart_item:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="cart is empty")
    if len(cart_item) != len(ids):
        raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Some selected cart items were not found",
    )
    total_price=Decimal("0.0")
    order_items:list[OrderItem]=[]
    for item in cart_item:
        if  not item.product:
           raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="A product in your cart is no longer available"
    )
        if item.product.stock < item.quantity:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="out of stock")
        if item.product.price!=item.price:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Price missmatch")
        total_price+=Decimal(str(item.price))*item.quantity
        order_items.append(OrderItem(
            product_id=item.product.id,
            quantity=item.quantity,
            price=item.price,

        ))
    expected_amount=total_price.quantize(Decimal("0.001"),rounding=ROUND_HALF_UP)
    received_amount=Decimal(str(payment_data.amount)).quantize( Decimal("0.001"),
        rounding=ROUND_HALF_UP)
      
    if received_amount != expected_amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payment amount mismatch"
        )
    address=await session.get(Shipping_address,payment_data.address_id)
    if not address or address.user_id!=user_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Invalid shipping address")
    order=Order(
        user_id=user_id,
        total_price=float(total_price),
        address_id=address.id
    )
    session.add(order)
    await session.flush()
    payment= await PaymentService.create_payment(session,payment_data,user_id,order.id)
    print("=====",payment)
    if not payment.is_paid:
        order.status=OrderStatus.failed
        session.add(order)
        await session.commit()    
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY,detail="Payment failed")
    order.status=OrderStatus.confrimed
    session.add(order)
    track=ShippingTrack(
        order_id=order.id,
        user_id=user_id,
        status=Shippingstatus.pending
    )
    session.add(track)
    #update order details
    for ord in order_items:
        ord.order_id =order.id
        session.add(ord)
        product=await  session.get(Product,ord.product_id,   with_for_update=True, populate_existing=True)
        if product:
            product.stock -=ord.quantity
    for item in cart_item:
        await session.delete(item)
    await session.commit()
    await session.refresh(order)
    stmt=(select (Order).where(Order.id==order.id)
          .options(selectinload(Order.items),
                   selectinload(Order.shipping_status),
                   selectinload(Order.shipping_address)
                   ))
    res= await session.execute(stmt)
    return res.scalar_one()

async def getuser_order(session:AsyncSession,user_id:int):
     stmt= select(Order).where(Order.user_id==user_id).options( selectinload(Order.shipping_address),selectinload(Order.shipping_status))
     res= await session.execute(stmt)
     return res.scalars().all()

async def get_order_by_id(session:AsyncSession,user_id:int,order_id:int):
     stmt=select(Order).where(Order.user_id==user_id,Order.id==order_id).options(
            selectinload(Order.shipping_status),
            selectinload(Order.items),
            selectinload(Order.shipping_address) 
        )
     res=await session.execute(stmt)
     result= res.scalar_one_or_none()
     return result
async def cancelled_order(session:AsyncSession,user_id:int,order_id:int):
     order= await get_order_by_id(session,user_id,order_id)
     if not order:
          raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Order not found")
     print(order.shipping_status.status)
     print("DB status:", order.shipping_status.status)
     print("Expected:", Shippingstatus.pending)
     print("DB status value:", order.shipping_status.status.value)
     print("Expected value:", Shippingstatus.pending.value)
     if not order.shipping_status or order.shipping_status.status !=Shippingstatus.pending:
          raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="NOT allowed")
     order.status=OrderStatus.cancelled
     order.shipping_status.status=Shippingstatus.cancelled
     await session.commit()
     await session.refresh(order)
     return order


async def all_order_place(
    session: AsyncSession,
    user_id: int | None = None,
    shipping_status: str | None = None,
):
    stmt = (
        select(Order)
        .where(Order.status == OrderStatus.confrimed)
        .options(
            selectinload(Order.items).selectinload(OrderItem.product),
            selectinload(Order.shipping_status),
            selectinload(Order.shipping_address)
        )
    )

    if user_id :
        stmt = stmt.where(Order.user_id == user_id)

    if shipping_status:
        stmt=stmt.join(Order.shipping_status).where(ShippingTrack.status==shipping_status)
    result= await session.execute(stmt)
    return result.scalars().unique().all()
    
     
     
    
    
    

