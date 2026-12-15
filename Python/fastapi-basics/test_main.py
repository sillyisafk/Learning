# Function names must start with test_, and
# the file must start with test_, or pytest won't find them.

from fastapi.testclient import TestClient
from main import app

client = TestClient(app) # It is a fake browser that talks to your app directly. No server is needed.

def test_root():
    response = client.get("/") # send requests, just like /docs does.
    assert response.status_code == 200 # assert means "this must be true." If it's false, the test fails.
    assert response.json() == {"message": "hello world"}

def test_square():
    response = client.get("/square/7")
    assert response.status_code == 200
    assert response.json() == {"number": 7, "square": 49}

def test_add():
    response = client.get("/add/3/4")
    assert response.json()["sum"] == 7

def test_square_rejects_text():
    response = client.get("/square/abc") 
    assert response.status_code == 422

def test_young_user_rejected():
    response = client.post("/users", json={"username": "Tim", "age": 10})
    assert response.status_code == 400
    assert response.json() == {"detail": "Too young"}
    print(response.json())  # A quick debugging trick: add print(response.json()) in the test and run uv run pytest -s. You'll see what the response really contained.

def test_shout():
    response = client.get("/shout/hello")
    assert response.status_code == 200
    assert response.json()["shout"] == "HELLO"

def test_product_not_found():
    response = client.get("/products/99")
    assert response.status_code == 404
    # assert response.json()["detail"] == "Product not found"
    assert response.json() == {"detail": "Product not found"}

def test_product_add():
    response = client.post("/products/5", json={"name": "Asustuf", "price": 9324.23})
    assert response.status_code == 201
    assert response.json() == {"name": "Asustuf", "price": 9324.23}