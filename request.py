from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    product_id : str = Field(...,min_length=3)
    name : str = Field(..., min_length=3, max_length=100,description="Name of Product")
    stock: float = Field(...,gt=0)
    price : float = Field(..., ge = 0)
    exp_date : str = Field(...,description="product expire date")


class ProductResponse(ProductCreate):
    pass


class AddToCartRequest(BaseModel):
    product_id: str
    quantity : float

class CartItemRespone(AddToCartRequest):
    name: str
    subtotal: float

