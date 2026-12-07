from typing import Annotated
from fastapi import APIRouter, Depends, Form, Query, UploadFile, File,HTTPException,status
from typing import Annotated
from account.User.model import User
from db.dependencies import SessionDep
from account.Product.schema import PaginatedProductout, ProductCreate, ProductOut, ProductUpdate
from account.dependencies.dep import get_current_user
from account.Product.service import Service

router = APIRouter(prefix="/api/product", tags=["Product"])

@router.post("/create_product", response_model=ProductOut)
async def create_product(
    sesion: SessionDep,
    title: str = Form(...),
    description: str = Form(...),
    price: float = Form(...),
    stock: int = Form(...),
    category: Annotated[list[int] | None, Form()] = None,
    image: UploadFile | None = File(None),
    admin_user: User = Depends(get_current_user)
):
    data = ProductCreate(
        title=title,
        description=description,
        price=price,
        stock=stock,
        category_id=category,
    )
    return await Service.prodcut_create(sesion, data, image)
@router.get("",response_model=PaginatedProductout)
async def get_all_product(session:SessionDep,category:list[str]|None=Query(None),
                          limit:int=Query(default=5,ge=1,le=100),
                          page:int=Query(default=1,ge=1)):
    return await Service.get_all_product(session,category,limit,page)
@router.get("/slug/{slug}")
async def get_product_slug(session:SessionDep,slug:str):
    return await Service.get_product_by_sulg(session,slug)
@router.get("/search",response_model=PaginatedProductout)
async def search_product(session:SessionDep,category:list[str]|None=Query(default=None),title:str|None=Query(default=None),description:str |None=Query(default=None)
                                 ,max_price:float|None=Query(default=None),min_price:float|None=Query(default=None),page:int=Query(default=1,ge=1)
                                 ,limit:int=Query(default=5,ge=1,le=100)):
    return  await Service.get_search_product(session,category,title,description,max_price,min_price,page,limit)


@router.patch("updated/{product_id}",response_model=ProductOut)
async def updated_products(session:SessionDep,product_id:str,title: str | None=Form(None),category_id: Annotated[list[int]|None,Form()]=None,
    description: str |None=Form(None),
    price: float | None=Form(None),
    stock: float | None=Form(None),
    image_url: UploadFile | None=File(None),
    user:User=Depends(get_current_user)):
    if not product_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="No product_id")
    data=ProductUpdate(
        title=title,
        description=description,
        price=price,
        stock=stock,
        category_id=category_id
        
    )
    product= await Service.update_product(session,product_id,data,image_url)
    print(product.title)
    for category in product.category:
         print(category.name)
    if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="No PRODUCTS")
    return product
@router.delete("/delte-product/{product_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_the_product(product_id:int,session:SessionDep,user:User=Depends(get_current_user)):
     return await Service.delete_product(session,product_id)
    

