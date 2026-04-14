from fastapi import FastAPI
from app.database import engine, Base
from app.routers import books, users
from app import models
from app.errors import register_exception_handlers

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Bookstore API", version="4.0")

# Register global error handlers
register_exception_handlers(app)

app.include_router(users.router)
app.include_router(books.router)


@app.get("/")
def root():
    return {"message": "Bookstore API v4 — search, filter, paginate!"}
