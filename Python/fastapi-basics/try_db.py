from sqlmodel import Session, select
from db_products import engine, Product

# INSERT A ROW
with Session(engine) as session: # opens a session and closes it automatically when the block ends.
    product = Product(name="AsusTuf", price=18999.99) # makes a Python object. It leaves out id, because the database creates it.
    session.add(product)            # stage it (not saved yet)
    session.commit()                # save it to MySQL               
    session.refresh(product)        # reload it so we can see the id MySQL gave
    print("Saved: ", product.id, product.name, product.price)


# READ ALL ROWS
with Session(engine) as session:
    products = session.exec(select(Product)).all()
    for p in products:
        print(p.id, p.name, p.price)



# How real systems handle money (-> mysql rounds float)
# They use DECIMAL, which stores exact values, for example
# "10 digits total, 2 after the decimal point."

# from decimal import Decimal

# class Product(SQLModel, table=True):
#     id: int | None = Field(default=None, primary_key=True)
#     name: str
#     price: Decimal = Field(max_digits=10, decimal_places=2)