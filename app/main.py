from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session

from app.database import engine, get_db, Base
from app import models

# This line creates the "books" table in the database if it doesn't exist yet
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Bookstore API", version="2.0")


# --- Pydantic Schemas (for request/response validation) ---


class BookCreate(BaseModel):
    title: str
    author: str
    price: float
    in_stock: bool = True


class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    price: Optional[float] = None
    in_stock: Optional[bool] = None


class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    price: float
    in_stock: bool

    model_config = {"from_attributes": True}  # allows converting DB model → Pydantic


# --- Endpoints ---


@app.get("/")
def root():
    return {"message": "Welcome to the Bookstore API v2 — now with a real database!"}


@app.get("/books", response_model=list[BookResponse])
def list_books(db: Session = Depends(get_db)):
    """Return all books from the database."""
    return db.query(models.BookModel).all()


@app.get("/books/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    """Return one book by ID."""
    book = db.query(models.BookModel).filter(models.BookModel.id == book_id).first()
    if book is None:
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")
    return book


@app.post("/books", response_model=BookResponse, status_code=201)
def create_book(book_data: BookCreate, db: Session = Depends(get_db)):
    """Add a new book to the database."""
    new_book = models.BookModel(**book_data.model_dump())
    db.add(new_book)  # stage the new book
    db.commit()  # write it to disk
    db.refresh(new_book)  # reload it (so we get the auto-generated id)
    return new_book


@app.put("/books/{book_id}", response_model=BookResponse)
def update_book(book_id: int, updates: BookUpdate, db: Session = Depends(get_db)):
    """Update one or more fields of an existing book."""
    book = db.query(models.BookModel).filter(models.BookModel.id == book_id).first()
    if book is None:
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")

    # Only update fields that were actually sent
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(book, field, value)

    db.commit()
    db.refresh(book)
    return book


@app.delete("/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    """Remove a book from the database."""
    book = db.query(models.BookModel).filter(models.BookModel.id == book_id).first()
    if book is None:
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")
    db.delete(book)
    db.commit()
    return {"message": f"Book '{book.title}' deleted successfully"}
