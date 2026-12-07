from fastapi import HTTPException,status
from sqlalchemy import select
from account.Product.model import Product
from sqlalchemy.ext.asyncio import AsyncSession
from account.Cart.model import Cart
from account.Cart.schema import CartItem, CartItemCreate, CartItemOut, CartSummary
from   sqlalchemy.orm import selectinload
class CartService:
    async def create_cart(user_id:int,data:CartItemCreate,session:AsyncSession):
        product=await session.get(Product,data.product_id)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Product not found")
        if product.stock<data.quantity:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Out of stock")
        stmt=select(Cart).where(Cart.user_id==user_id, Cart.product_id==data.product_id)
        result=await session.execute(stmt)
        item=result.scalar_one_or_none()
        if item:
            item.quantity+=data.quantity
            item.price=product.price
        else:
            item = Cart(
    user_id=user_id,
    product_id=data.product_id,
    quantity=data.quantity,
    price=product.price
)
            session.add(item)
        await session.commit()
        await session.refresh(item)
        print("========== CART SAVED ==========")
        print("Cart ID:", item.id)
        print("User ID:", item.user_id)
        print("Product ID:", item.product_id)
        print("Quantity:", item.quantity)
        print("Price:", item.price)
        return CartItemOut(
            id=item.id,
            product_id=item.product_id,
            user_id=item.user_id,
            title=product.title,
            quantity=item.quantity,
            price=item.price,
            total=round(product.price * item.quantity,2)

        )
    async def list_cart_user(session:AsyncSession,user_id)->CartSummary:
        stmt=select(Cart).where(Cart.user_id==user_id).options(selectinload(Cart.product))
        res= await session.execute(stmt)
        cart_items=res.scalars().all()
        cart:list[CartItemOut]=[]
        total_quantity=0
        total_price=0.00
        for item in cart_items:
            if not item.product:
                continue
            price=item.price
            quantity=item.quantity
            total=price*quantity
            total_price+=total
            total_quantity+=quantity
            cart.append(CartItemOut(
                id=item.id,
                product_id=item.product_id,
                title=item.product.title,
                user_id=user_id,
                quantity=quantity,
                price=price,
                total=total
            ))
        return CartSummary(
            item=cart,
            total_stock=total_quantity,
            total_price=total_price
        )
    async def cart_item(session:AsyncSession,product_id:int,user_id:int,de:int):
        product= await session.get(Product,product_id)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Product Not found")
        
        stmt=select(Cart).where(Cart.user_id==user_id,Cart.product_id==product_id)
        res= await session.execute(stmt)
        item=res.scalar_one_or_none()
        if not item:
            if de<0:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="NO Product")
            if product.stock<de:
                  raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="NO Product")
            new_item=Cart(
                user_id=user_id,
                product_id=product_id,
                quantity=1,
                price=product.price
            )
            session.add(new_item)
            await session.commit()
            await session.refresh(new_item)
            return CartItemOut(
                id=new_item.id,
                user_id=new_item.user_id,
                product_id=new_item.product_id,
                title=product.title,
                quantity=new_item.quantity,
                price=new_item.price,
                total=round(product.price * new_item.quantity,2)
            )
        new_quantity=item.quantity+de
        if new_quantity<=0:
            await session.delete(item)
            await session.commit()
            return {"msg":"deleted"}
        if product.stock < new_quantity:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="NO Product")
        item.quantity=new_quantity
        item.price=product.price
        await session.commit()
        await session.refresh(item)
        return CartItemOut(
                        id=item.id,
                        user_id=item.user_id,
                        product_id=item.product_id,
                        title=product.title,
                        quantity=item.quantity,
                        price=item.price,
                        total=round(product.price * item.quantity,2)
                    )
     
    async def delete_cart_item(session:AsyncSession,cart_item_id:int):
        item= await session.get(Cart,cart_item_id)
        if not item:
           raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="item not in cart")
        await session.delete(item)
        await session.commit()
        return item
        

