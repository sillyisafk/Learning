# PATH PARAMETER


from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "hello world"}

@app.get("/hello/{name}")
async def greet(name: str):
    return {"message":f"Hello {name}"}

@app.get("/square/{number}")
async def square(number: int):
    return {"number": number, "square" : number ** 2}

@app.get("/shout/{word}")
async def shout(word: str):
    return {"message":word, "shout": word.upper()}

@app.get("/add/{a}/{b}")
async def add(a: int, b: int):
    return {"a": a, "b": b, "sum": a + b}


# QUERY PARAMETER
@app.get("/items")
async def list_items(limit: int | None = None, skip: int = 0  ):
    if limit:
        return {"skip": skip, "limit": limit}
    return {"skip": skip  }


@app.get("/search")
async def search(q: str):
    return {"q": q}


@app.get("/find")
async def find(name: str | None = None):
    if name:
        return {"result": f"Looking for {name}"}
    return {"result": "No name given"}


@app.get("/greet")
async def greet(name: str, shout: bool = False ):
    if shout is True:
        return {"name":name.upper()}

@app.get("/multiply")
async def multiply(a: int, b: int=2):
    return {"multiply": a*b}

# MIXING QUERY AND PATH PARAMETER

@app.get("/users/{user_id}/posts")
async def user_posts(user_id: int, limit: int = 5, draft: bool = False):
    return {"user_id": user_id,"limit": limit, "draft": draft }

# WE CAN DISPLAY DATA IN OTHER FORMATS THAN JSON ALSO
# LIKE IN PLAIN TEXT OR HTMLRESPONSE 
# IN BACKEND MOSTLY WE WILL DEAL WITH JSON ONLY

@app.get("/hi")
async def hiee():
    return "hEEELLOO" # it gives json

from fastapi.responses import PlainTextResponse
@app.get("/hiee", response_class=PlainTextResponse)
async def hi():
    return "\"Hieee there\"" # it gives plain text


from fastapi.responses import HTMLResponse
@app.get("/page", response_class=HTMLResponse)
async def page():
    return "<h1>Hello</h1><p>This is a page</p>" # it gives html page


# POST -> A post request lets a user send data , like creating a new item
#         That data travels in the request body, usually as JSON, not in URL


from pydantic import BaseModel

class Item(BaseModel):
    name: str
    price: float
    in_stock: bool = True


@app.post("/items")
async def create_item(item:Item):
    return {"message": "Item created", "item": item}

@app.post("/items/total")
async def item_total(item: Item):
    tax = item.price * 0.18
    return {"name": item.name, "price": item.price, "price_with_tax": item.price + tax}

@app.post("/items/discount")
async def disc_item(item: Item):
    disc = item.price * 0.10
    return {"name": item.name, "price": item.price, "price_with_dicount": item.price - disc}





# COMMON STATUS CODE TO REMEMBER:
#   200 OK
#   201 Created ( good for POST)
#   400 the client sent something wrong
#   404 not found
#   422 the data failed validation (Pydantic does this)



# trying to understand backend T-T ( CLAUDE'S CODE BELOW )
#########################################################################################
# from pydantic import BaseModel

# class Task(BaseModel):
#     title: str
#     done: bool = False

# tasks = {}        # a dict: id -> task
# next_id = 1

# @app.post("/tasks")
# async def create_task(task: Task):
#     global next_id
#     tasks[next_id] = task
#     next_id += 1
#     return {"id": next_id - 1, "title": task.title, "done": task.done}

# @app.get("/tasks")
# async def list_tasks():
#     return tasks

# @app.put("/tasks/{task_id}")
# async def update_task(task_id: int, task: Task):
    #  if task_id not in tasks:     
    #     raise HTTPException(status_code=404, detail="Task not Found")                        
    #     return {"error": "Task not found"}
#     tasks[task_id] = task
#     return {"id": task_id, "title": task.title, "done": task.done}

# @app.delete("/tasks/{task_id}")
# async def delete_task(task_id: int):
#     if task_id not in tasks:
#         return {"error": "Task not found"}
#     del tasks[task_id]
#     return {"message": "Deleted"}
#########################################################################################



# A RESPONSE MODEL
# Response Model: controlling what you send back

class UserIn(BaseModel):
    username: str
    passwrod: str
    email: str | None = None

class UserOut(BaseModel):
    username: str
    email: str | None=None

# @app.post("/signup")
# async def signup(user: UserIn):
#     return user # this will throw out the password too so we make a new model for that -> UserOut
    
@app.post("/signup", response_model=UserOut)  # (B) rule for what goes OUT
async def signup(user: UserIn):               # (A) rule for what comes IN
    return user

# How the above code works ?? 
# signup function returns user(UserIn) but the response_model=UserOut in 
# decorator helps filter out the info as UserOut and it return the matching thing and
# extra thing from UserOut

class ProductIn(BaseModel):
    name: str
    price: float
    cost_price: float

class ProductOut(BaseModel):
    name: str
    price: float

# here when we do price = "21"  it takes it as success
# to do it strict we do -> price: StrictFloat  also we import StrictFlaot from pydantic

@app.post("/products", response_model=ProductOut, status_code=201)
async def show_prod(prod: ProductIn):
    return prod

# COMMON STATUS CODE TO REMEMBER:
#   200 [OK]                -> a normal successful GET
#   201 [Created]           -> a POST that creates something
#   204 [No Content]        -> success with nothing to send back (often DELETE)
#   400 [Bad Request]       -> the client sent something wrong
#   404 [not found]         -> the thing doesn't exist
#   422 [Validation Error]  -> Pydantic rejected the data(automatic)
#   409 [Conflict]          -> the ID is taken

#   Which to use?
#   Use 204 if the frontend only needs to know it worked. That's the usual REST convention for DELETE.
#   Use 200 with a message if you want something to show or log.

# A handy way to remember it: 2xx means success, 4xx means the client made a mistake,
# and 5xx means the server broke.


# HANDLING ERRORS

class User(BaseModel):
    username: str
    age: int 
    email: str | None = None

from fastapi import HTTPException

@app.post("/users")
async def welcome(user: User):
    if not user.username.strip():
        raise HTTPException(status_code=400, detail="no username provided")
    if user.age < 13:
        raise HTTPException(status_code=400, detail="Too young")
        # return {"error": "Too young"}
    return {"message": f"Welcome {user.username}"}

# here raise stops the function on that line, so the welcome message is never reached
# "detail" is the message the user sees


products = {1: "Keyboard", 2: "Mouse"}

# @app.get("/products/{product_id}")
# async def get_product(product_id: int):
#     if product_id not in products:
#         raise HTTPException(status_code=404, detail="Product not found")
#     return {"id": product_id, "name": products[product_id]}



# PUT and DELETE

class Product(BaseModel):
    name: str
    price: float

# fake storage
products = {
    1: {"name": "Keyboard", "price": 49.99},
    2: {"name": "Mouse", "price": 19.99}
}

@app.get("/products/{product_id}")
async def get_product(product_id: int):
    if product_id not in products:
        raise HTTPException(status_code=404, detail="Product not found")
    return products[product_id]

@app.post("/products/{product_id}", status_code=201)
async def create_prod(product_id: int, product:Product):
    if product_id in products:
        raise HTTPException(status_code=409, detail="Product already exists")
    products[product_id] = product.model_dump()
    # product.model_dump() turns the pydantic object into a plain dict,
    # so it matches the other entries
    return products[product_id]

@app.put("/products/{product_id}")
async def update_product(product_id: int, product: Product):
    if product_id not in products:
        raise HTTPException (status_code=404, detail="Product not found")
    products[product_id] = product.model_dump()
    return products[product_id]

@app.delete("/products/{product_id}", status_code=204)
async def delete_product(product_id: int):
    if product_id not in products:
        raise HTTPException (status_code=404, detail="Product not found")
    del products[product_id]
    return {"product_id": product_id, "message": "Deleted"}
    


