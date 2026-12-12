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