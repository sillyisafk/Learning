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
