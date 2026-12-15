from fastapi import FastAPI, HTTPException
from sqlmodel import SQLModel, Session, select
from db_products import engine, Product

app = FastAPI()

class ProductIn(SQLModel):   # what the user sends (no id)
    name: str
    price: float

@app.post("/products", response_model=Product, status_code=201)
def create_product(product: ProductIn):
    db_product = Product(name=product.name, price=product.price)
    with Session(engine) as session:
        session.add(db_product)
        session.commit()
        session.refresh(db_product)
        return db_product

@app.get("/products", response_model=list[Product])
def list_products():
    with Session(engine) as session:
        return session.exec(select(Product)).all()

@app.get("/products/{product_id}", response_model=Product)
def get_product(product_id: int):
    with Session(engine) as session:
        product = session.get(Product, product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product

@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    with Session(engine) as session:
        product = session.get(Product, product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        session.delete(product)
        session.commit()
        return {"message": "Deleted", "product_id": product_id}

@app.put("/products/{product_id}", response_model=Product)
def update_product(product_id: int, product: ProductIn):
    with Session(engine) as session:
        db_product = session.get(Product, product_id)
        if not db_product:
            raise HTTPException(status_code=404, detail="Product not found")
        db_product.name = product.name
        db_product.price = product.price
        session.add(db_product)
        session.commit()
        session.refresh(db_product)
        return db_product

# PUT vs PATCH
    # PUT replaces the entire item, so you send all fields.
    # PATCH changes only the fields you send.
    # It's the "update just the price" case, and it
    # takes a bit more code. You don't need it now, but it's
    # a good thing to know.
    
# PATCH: CHANGES ONLY SOME FIELDS

# STEP 1: A model where everythong is optional
class ProductUpdate(SQLModel):
    name: str | None = None
    price: float | None = None

# STEP 2: the endpoints
@app.patch("/products/{product_id}", response_model=Product)
def patch_product(product_id: int, product: ProductUpdate):
    with Session(engine) as session:
        db_product = session.get(Product, product_id)
        if not db_product:
            raise HTTPException(status_code=404, detail="Product not found")
        changes = product.model_dump(exclude_unset=True) #turns the input into a dictionary containing only the fields the user actually sent
        # If the body is {"price": 25}, you get {"price": 25}. The name isn't in there at all, even though the model has a name field.
        for key, value in changes.items(): # loop updates whichever fields were sent
            setattr(db_product, key, value)  # setattr(db_product, "price", 25) does the same thing as db_product.price = 25, but with the field name held in a variable.

        session.add(db_product)
        session.commit()
        session.refresh(db_product)
        return db_product

    # also when checking in /docs 
    # You just delete the one you don't want to change
    # before you click Execute. For a price-only change,
    # the body should be: {"price": 324.32}
    