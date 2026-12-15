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
print("Table created")
    