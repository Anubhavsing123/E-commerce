from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from account.Product.model import Product, Category
from account.Product.schema import CategoryCreate, CategoryDelete, CategoryOut, PaginatedProductout, ProductCreate, ProductOut, ProductUpdate
from fastapi import Request, UploadFile
from sqlalchemy import and_, select,func
from account.Product.utilis import generate_sulg, save_upload_file
from sqlalchemy.orm import selectinload

class Service:
    async def create_Category(session: AsyncSession, caterogy: CategoryCreate) -> CategoryOut:
        cat = Category(name=caterogy.name)
        session.add(cat)
        await session.commit()
        await session.refresh(cat)
        return cat

    async def fetch_category(session: AsyncSession) -> list[CategoryOut]:
        stmt = select(Category)
        res = await session.scalars(stmt)
        return res.all()

    async def delete_category(session: AsyncSession, data: CategoryDelete):
        query = select(Category).where(Category.id == data.id)
        res = await session.scalar(query)
        if not res:
            return {"msg": "not found"}
        await session.delete(res)
        await session.commit()
        return {"msg": "ok"}

    
    async def prodcut_create(session: AsyncSession, data: ProductCreate, image: UploadFile|None=None) -> Product:
        if data.stock < 0:
            raise ValueError("stock cannot be negative")

        cate = []
        if data.category_id:
            print("CATEGORY IDS:", data.category_id)

            stmt = select(Category).where(Category.id.in_(data.category_id))
            res = await session.execute(stmt)
            cate = res.scalars().all()
            print("CATEGORIES:", cate)
        product_dict=data.model_dump(exclude={"category_id"})
        if not product_dict.get("slug"):
                product_dict["slug"]=generate_sulg(product_dict.get("title"))
            

        image_path = await save_upload_file(image, "products")

        new_product = Product(
            **product_dict,
            
            image_url=image_path,
            category=cate,
        )
        session.add(new_product)
        await session.commit()
       
        return new_product

    
    async def get_all_product(session:AsyncSession,name:list[str] |None=None,limit:int=5,
                              page:int=1, 
                              )->dict:
        
        stmt=select(Product).options(selectinload(Product.category))
        
        if name:
            print("name",name)
            stmt=stmt.join(Product.category).where(Category.name.in_(name)).distinct()
            print("===stmt",stmt)
        count_stmt=stmt.with_only_columns(func.count(Product.id)).order_by(None)
        total= await session.scalar(count_stmt)
        stmt=stmt.limit(limit).offset((page-1)*limit)
        result= await session.execute(stmt)
        products = result.scalars().all()
        for i in products:
            print(i.title)
            print(i.category)
        
        return {
                    "total":total,
                    "page":page,
                    "limit":limit,
                    "items":products
                }
    async def get_product_by_sulg(session:AsyncSession,slug)->ProductOut |None:
        stmt=select(Product).options(selectinload(Product.category)).where(Product.slug==slug)
        res= await session.execute(stmt)
        result=res.scalar()
        return result
    async def get_search_product(session:AsyncSession,category: list[str]|None=None,title:str|None=None,description:str|None=None
                                 ,max_price:float|None=None,min_price:float|None=None,page:int=1,
                                 limit:int=5)->dict:
        stmt=select(Product).options(selectinload(Product.category))
        if category:
            stmt=stmt.join(Product.category).where(Category.name.in_(category)).distinct()
        filters=[]
        if title:
            title = title.strip()
            filters.append(Product.title.ilike(f"%{title}%"))
        if description:
            description= description.strip()
            filters.append(Product.description.ilike(f"%{description}%"))
        if max_price is not None:
            filters.append(Product.price<=max_price)
        if min_price is not None:
            filters.append(Product.price>=min_price)
        if filters:
            stmt=stmt.where(and_(*filters))
        count_stmt=stmt.with_only_columns(func.count(Product.id)).order_by(None)
        total= await session.scalar(count_stmt)
        stmt=stmt.limit(limit).offset((page-1)*limit)
        result= await session.execute(stmt)
        products = result.scalars().all()
        for i in products:
            print(i.title)
            print(i.price)
                
        return {
                            "total":total,
                            "page":page,
                            "limit":limit,
                            "items":products
                        }
    async def update_product(session:AsyncSession,product_id,data:ProductUpdate,image_url:UploadFile|None=None)->ProductOut:
        stmt=select(Product).options(selectinload(Product.category)).where(Product.id==product_id)
        res= await session.execute(stmt)
        product= res.scalar_one_or_none()
        print("======update",product)
        print(product.category)
      
        if not product:
            return None
        if data.category_id is not None:
            cate=select(Category).where(Category.id.in_(data.category_id))
            res=await session.execute(cate)
            product.category=res.scalars().all()
        for key,value in data.model_dump(exclude={"category_id"},exclude_none=True).items():
            setattr(product,key,value)
        if image_url is not None:
            image_path= await save_upload_file(image_url,"products")
            product.image_url=image_path
        await session.commit()
        await session.refresh(product)
        return product
    async def delete_product(session:AsyncSession, product_id:int)->bool:
            stmt=select(Product).where(Product.id==product_id)
            res=await session.execute(stmt)
            prod=res.scalar_one_or_none()
            if not prod:
                return None
            await session.delete(prod)
            await session.commit()
            return True
    



        



        