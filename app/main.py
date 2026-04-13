from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="Bookstore API", version="1.0")


# --- Data Model ---


class Book(BaseModel):
    title: str
    author: str
    price: float
    in_stock: bool = True  # default is True if not provided


class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    price: Optional[float] = None
    in_stock: Optional[bool] = None


# --- Temporary In-Memory Storage ---
# Think of this as a notebook we write to while the app is running.
# It resets every time you restart the server (we fix this in Module 3).

books_db: list[dict] = [
    {
        "id": 1,
        "title": "Clean Code",
        "author": "Robert Martin",
        "price": 35.0,
        "in_stock": True,
    },
    {
        "id": 2,
        "title": "The Pragmatic Programmer",
        "author": "Andrew Hunt",
        "price": 42.0,
        "in_stock": True,
    },
    {
        "id": 3,
        "title": "Python Crash Course",
        "author": "Eric Matthes",
        "price": 29.0,
        "in_stock": False,
    },
]
next_id = 4  # tracks what ID to give the next new book


# --- Helper ---


def find_book(book_id: int):
    """Search our list and return the book, or None if not found."""
    for book in books_db:
        if book["id"] == book_id:
            return book
    return None


# --- Endpoints ---


@app.get("/")
def root():
    return {"message": "Welcome to the Bookstore API!"}


@app.get("/books")
def list_books():
    """Return all books."""
    return books_db


@app.get("/books/{book_id}")
def get_book(book_id: int):
    """Return a single book by its ID."""
    book = find_book(book_id)
    if book is None:
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")
    return book


@app.post("/books", status_code=201)
def create_book(book: Book):
    """Add a new book. FastAPI validates the request body against Book model."""
    global next_id
    new_book = {"id": next_id, **book.model_dump()}
    books_db.append(new_book)
    next_id += 1
    return new_book


@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    """Remove a book by ID."""
    book = find_book(book_id)
    if book is None:
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")
    books_db.remove(book)
    return {"message": f"Book '{book['title']}' deleted successfully"}
