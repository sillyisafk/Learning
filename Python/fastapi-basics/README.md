# FastAPI Basics

A practise project from learning Python backend developement with FastAPI and MYSQL

## What's inside

| File | What it does |
|---|---|
| `main.py` | FastAPI basics: path and query parameters, request bodies, response models, status codes, error handling |
| `db_products.py` | MySQL connection (SQLModel engine) and the `Product` table |
| `try_db.py` | Script that inserts and reads rows using a session |
| `app_db.py` | FastAPI app with full CRUD on MySQL |
| `test_main.py` | pytest tests for the endpoints in `main.py` |


## Endpoints in `app_db.py`

| Method | Path | What it does |
|---|---|---|
| POST | `/products` | Create a product |
| GET | `/products` | List all products |
| GET | `/products/{id}` | Get one product (404 if missing) |
| PUT | `/products/{id}` | Replace a product |
| PATCH | `/products/{id}` | Update only some fields |
| DELETE | `/products/{id}` | Delete a product |

## How to run

1. Install dependencies: `uv sync`
2. Set up MySQL: create a database `learning_db` and a user `fastapi_user`
3. Create a `.env` file in this folder: `DB_PASSWORD=your-password`
4. Start the app: `uv run fastapi dev app_db.py`
5. Open `http://127.0.0.1:8000/docs`

## Run the tests

```
uv run pytest
```

## What I learned

- Routing, validation with Pydantic, and response models
- Status codes and error handling with `HTTPException`
- CRUD with SQLModel on MySQL, including sessions
- Writing tests with pytest and `TestClient`