from http import HTTPStatus
from turtledemo.penrose import dart
from typing import List

from fastapi import FastAPI, HTTPException
from starlette import status

from request import ProductCreate, ProductResponse, AddToCartRequest, CartItemRespone

app = FastAPI(title="POS System API")


# ------Models----------

class Product:

    def __init__(self, prod_id: str, name: str, quantity: float, price: float, exp_date: str):
        self.product_id = prod_id
        self.name = name
        self.stock = quantity
        self.price = price
        self.exp_date = exp_date

    def display(self):
        return f"Product ID - {self.product_id} | Product Name - {self.name} | Stock - {self.stock} | Price - {self.price} | Expire date - {self.exp_date}"


class CartItem:

    def __init__(self, product: Product, quantity: float):
        self.product = product
        self.quantity = quantity

    def get_total(self):
        return self.product.price * self.quantity


# In-Memory Storages

products: List[Product] = [] # List[Product] mean this is list which store objects of Product Class
cart : List[CartItem] = []


def find_product_by_id(prod_id :str):
    for product in products:
        if product.product_id == prod_id:
            return product

    return None


# -------------- Product API -----

@app.post("/products")
def add_product(data : ProductCreate):

    existing = find_product_by_id(data.product_id)

    if existing:

        raise HTTPException(status_code=400,detail="Product Already Exists")


    product = Product(prod_id=data.product_id,name=data.name,quantity=data.stock,
                      price=data.price,exp_date=data.exp_date)

    products.append(product)

    return {"message" : f"{product.name} added successfully"}

@app.get("/products")
def view_products():

    product_reponses = []

    for product in products:

        product_resp = ProductResponse(product_id=product.product_id,name=product.name,stock=product.stock,
                                       price=product.price,exp_date=product.exp_date)

        product_reponses.append(product_resp)

    return product_reponses


#--- Cart API ---
@app.post("/cart")
def add_to_cart(data: AddToCartRequest):

    product = find_product_by_id(data.product_id)

    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product Not Found")

    if data.quantity > product.stock:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Not enough Stock")

    item = CartItem(product=product,quantity=data.quantity)

    cart.append(item)

    return {"messege" : f"{product.name} added to cart"}

@app.get("/")
def view_cart():

    totoal = 0
    items = []

    for item in cart:
        subtotal = item.get_total()
        totoal += subtotal

        items.append(CartItemRespone(product_id=item.product.product_id,name=item.product.name,
                                     subtotal=subtotal,quantity=item.quantity))

    return {
        "items" : items,
        "total" : totoal
    }

 #----- checkout api ----

@app.post("/checkout")
def checkout():

    if not cart:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart is Empty")

    total = 0
    bill = []

    for item in cart:
        subtotal = item.get_total()
        total += subtotal

        item.product.stock -= item.quantity

        bill.append({
            "product" : item.product.name,
            "quantity" : item.product.price,
            "subtotal" : subtotal
        })

    cart.clear()

    return {
        "message " : "Payment Successfully",
        "bill " : bill,
        "grand total " : total
    }



#github.com/DinalSanjula/fastapi_pos
