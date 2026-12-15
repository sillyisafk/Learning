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
    
    