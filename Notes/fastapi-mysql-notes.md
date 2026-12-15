# FastAPI + MySQL (SQLModel) - Notes

**Flow in one line:**
MySQL server -> database -> user -> Python packages -> `.env` -> engine -> table model -> create tables -> session -> endpoints

```
Your FastAPI code --> pymysql (translator) --> MySQL server --> database --> tables
```

---

## Part A: MySQL setup (once, in WSL)

Terminal:

```
sudo apt install mysql-server
sudo service mysql start
sudo mysql
```

Inside `mysql>`:

```sql
CREATE DATABASE learning_db;
CREATE USER 'fastapi_user'@'localhost' IDENTIFIED BY 'password';
GRANT ALL PRIVILEGES ON learning_db.* TO 'fastapi_user'@'localhost';
FLUSH PRIVILEGES;
SHOW DATABASES;
```

Change the password later:

```sql
ALTER USER 'fastapi_user'@'localhost' IDENTIFIED BY 'new-password';
FLUSH PRIVILEGES;
```

- Server = the program, database = a container for tables, user = the app's own login.
- Use a separate user so the app never connects as `root`.
- Use letters and numbers in the password (no `@ : / #`, they break the connection URL).

Log in as the app user to test:

```
mysql -u fastapi_user -p learning_db
```

---

## Part B: Python setup (per project)

```
uv add sqlmodel pymysql cryptography python-dotenv
```

| Package | Why |
|---|---|
| sqlmodel | turns Python classes into tables |
| pymysql | lets Python talk to MySQL |
| cryptography | needed for MySQL 8 login |
| python-dotenv | reads the `.env` file |

Create `.env`:

```
DB_PASSWORD=your-password
```

Add `.env` to `.gitignore` so the password never goes to GitHub. Check with `git status`: `.env` must not appear.

---

## Part C: db_products.py (connection + table)

```python
import os
from dotenv import load_dotenv
from sqlmodel import SQLModel, Field, create_engine

load_dotenv()
password = os.getenv("DB_PASSWORD")
engine = create_engine(f"mysql+pymysql://fastapi_user:{password}@localhost/learning_db")

class Product(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    price: float

SQLModel.metadata.create_all(engine)
```

- **engine** = the connection to MySQL.
- `table=True` makes the class a table (class = table, object = row).
- `primary_key=True` + `default=None` = MySQL generates the id (auto_increment).
- `create_all` creates the **tables** (not the database) if they don't exist.
- `create_all` does NOT change a table that already exists. To change columns: `DROP TABLE product;` and run again.
- SQLModel names the table after the class in lowercase (`product`).

Check in MySQL:

```sql
SHOW TABLES;
DESCRIBE product;
SELECT * FROM product;
```

---

## Part D: try_db.py (sessions)

```python
from sqlmodel import Session, select
from db_products import engine, Product

# INSERT
with Session(engine) as session:
    product = Product(name="Keyboard", price=49.99)
    session.add(product)        # stage (not saved yet)
    session.commit()            # save to MySQL
    session.refresh(product)    # reload to get the id MySQL gave

# READ
with Session(engine) as session:
    products = session.exec(select(Product)).all()
```

- **Session** = a conversation with the database.
- Changes are saved only on `commit()`.
- `with Session(engine) as session:` closes the session automatically.

---

## Part E: app_db.py (the FastAPI app)

```python
from fastapi import FastAPI, HTTPException
from sqlmodel import SQLModel, Session, select
from db_products import engine, Product

app = FastAPI()

class ProductIn(SQLModel):          # input: what the user sends (no id)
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
```

- `ProductIn` = input shape (no id). `Product` = table + output shape (with id). Same idea as `UserIn` / `UserOut`.
- `response_model=Product` filters/shapes what is sent back.
- `session.get(Product, id)` fetches one row by primary key (returns `None` if missing -> 404).
- `status_code=201` = "created" for POST.
- `def` (not `async def`) because database calls are blocking.

Run:

```
uv run fastapi dev app_db.py
```

Test in `/docs`, then stop and restart the server: the data is still there (persistence).

---

## Status codes to remember

| Code | Meaning |
|---|---|
| 200 | OK |
| 201 | Created (POST) |
| 400 | Bad request (client's fault) |
| 404 | Not found |
| 422 | Validation error (Pydantic, automatic) |

---

## Common mistakes

- `table=true` -> must be `table=True`.
- Forgetting `session.commit()` -> nothing is saved.
- Pushing `.env` to GitHub -> never; keep it in `.gitignore`.
- Starting a command without `sudo service mysql start` after reopening WSL -> connection refused.



# What I understood .... (ohh btw we have to install drivers also in python i forgot that)

so to add a real database with our backend 
first we installed sql by -> sudo apt install mysql-server
then we started the sql service by -> sudo service mysql start
then we enter into mysql by -> sudo mysql
then we created a databse in mysql by ( in mysql ) -> create database learning_db;
then we created a user and user password for this database by ( in mysql ) -> CREATE USER 'fastapi_user'@'localhost' IDENTIFIED BY 'our-password';
GRANT ALL PRIVILEGES ON learning_db.* TO 'fastapi_user'@'localhost';
FLUSH PRIVILEGES;
SHOW DATABASES; -> ( to see the db )

 Extras - (changed password for the db )
by ( in mysql ) ->  ALTER USER 'fastapi_user'@'localhost' IDENTIFIED BY 'new-password';

then then we created table .. how ? -> soo we made a db_products.py and in that -> we do ->
from dotenv import load_dotenv
from sqlmodel import SQLModel, Field, create_engine

then we load_dotenv() -> store our password in password variable -> then we make an engine by 
-> engine = create_engine(f"mysql+pymysql://fastapi_user:{password}@localhost/learning_db") {  I think this file connects our database to app }
then we added a class Product and it has param (SQLModel, table=true) and the details of table like id, name, price
then we called our createall function from SQLModel passing engine as a param to create the db (table) then we print("table created") -> to print the table 

then we showed table by ( in mysql ) -> SHOW tables;
then we describe product ( here product is our table name ) ( in mysql ) -> DESCRIBE product;
then we used SELECT * FROM product; to see the table

then we make an file try_db.py where we add and show the data from the table then we see that same data in mysql by doing SELECT * FROM product

then we make our app_db.py to see how things work ( this is like we created another app here )
then we write class -> what the user will type class ProductIn and it inheriting from SQLModel
then we write post in post we use respones_model=Product so that user when we return db_product user can see the id also we did something very similar in UserIn and UserOut at our /signup route i remember

then we write get ( it gives a list of all products from the table )
then we write another get ( that , when user inputs product_id then it shows that product only )


so this is what I understood till now

please everything in the good flow show that i can write these in my notes ( db part )