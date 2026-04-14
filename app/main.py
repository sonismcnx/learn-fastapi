from fastapi import FastAPI
from app.database import engine, Base
from app.routers import books, users
from app import models

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Bookstore API", version="3.0")

app.include_router(users.router)
app.include_router(books.router)


@app.get("/")
def root():
    return {"message": "Bookstore API v3 — with authentication!"}
