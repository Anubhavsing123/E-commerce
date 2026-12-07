from pydantic import BaseModel, field_validator

class Categroy(BaseModel):
    name: str

class CategoryCreate(Categroy):
    pass

class CategoryOut(BaseModel):
    id: int
    name: str
    model_config = {"from_attributes": True}

class CategoryDelete(BaseModel):
    id: int

class Product(BaseModel):
    title: str
    description: str
    price: float
    stock: int

class ProductCreate(Product):
    category_id: list[int] | None = None

class ProductOut(Product):
    id: int
    title: str
    description: str
    price: float
    slug: str
    stock: float
    image_url: str | None
    category: list[CategoryOut] 
    model_config = {"from_attributes": True}

class PaginatedProductout(BaseModel):
    total:int
    page:int
    limit:int
    items:list[ProductOut]
class ProductUpdate(BaseModel):
    title: str | None=None
    description: str |None=None
    price: float | None=None
    stock: float | None=None
   
    category_id: list[int] | None = None
    
    
