from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from app.database import get_db
from app import models
from app.auth import get_current_user
from app.errors import BookstoreException

router = APIRouter(prefix="/books", tags=["Books"])


# --- Schemas (unchanged from Module 4) ---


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
    owner_id: Optional[int] = None
    model_config = {"from_attributes": True}


class PaginatedBooks(BaseModel):
    total: int
    skip: int
    limit: int
    results: list[BookResponse]


# --- Endpoints ---


@router.get("", response_model=PaginatedBooks)
def list_books(
    db: Session = Depends(get_db),
    # Search
    q: Optional[str] = Query(None, description="Search in title or author"),
    author: Optional[str] = Query(None, description="Filter by author name"),
    in_stock: Optional[bool] = Query(None, description="Filter by availability"),
    min_price: Optional[float] = Query(None, ge=0, description="Minimum price"),
    max_price: Optional[float] = Query(None, ge=0, description="Maximum price"),
    # Pagination
    skip: int = Query(0, ge=0, description="How many records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Max records to return"),
):
    """
    List books with optional search, filtering, and pagination.
    All parameters are optional — omit any to skip that filter.
    """
    query = db.query(models.BookModel)

    # Apply filters only if the parameter was provided
    if q:
        query = query.filter(
            models.BookModel.title.ilike(f"%{q}%")
            | models.BookModel.author.ilike(f"%{q}%")
        )
    if author:
        query = query.filter(models.BookModel.author.ilike(f"%{author}%"))
    if in_stock is not None:
        query = query.filter(models.BookModel.in_stock == in_stock)
    if min_price is not None:
        query = query.filter(models.BookModel.price >= min_price)
    if max_price is not None:
        query = query.filter(models.BookModel.price <= max_price)

    total = query.count()  # total matching records
    books = query.offset(skip).limit(limit).all()  # slice for this page

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "results": books,
    }


@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(models.BookModel).filter(models.BookModel.id == book_id).first()
    if not book:
        raise BookstoreException(status_code=404, detail=f"Book {book_id} not found")
    return book


@router.post("", response_model=BookResponse, status_code=201)
def create_book(
    book_data: BookCreate,
    db: Session = Depends(get_db),
    current_user: models.UserModel = Depends(get_current_user),
):
    new_book = models.BookModel(**book_data.model_dump(), owner_id=current_user.id)
    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    return new_book


@router.put("/{book_id}", response_model=BookResponse)
def update_book(
    book_id: int,
    updates: BookUpdate,
    db: Session = Depends(get_db),
    current_user: models.UserModel = Depends(get_current_user),
):
    book = db.query(models.BookModel).filter(models.BookModel.id == book_id).first()
    if not book:
        raise BookstoreException(status_code=404, detail=f"Book {book_id} not found")
    if book.owner_id != current_user.id:
        raise BookstoreException(status_code=403, detail="You don't own this book")

    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(book, field, value)
    db.commit()
    db.refresh(book)
    return book


@router.delete("/{book_id}")
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: models.UserModel = Depends(get_current_user),
):
    book = db.query(models.BookModel).filter(models.BookModel.id == book_id).first()
    if not book:
        raise BookstoreException(status_code=404, detail=f"Book {book_id} not found")
    if book.owner_id != current_user.id:
        raise BookstoreException(status_code=403, detail="You don't own this book")

    db.delete(book)
    db.commit()
    return {"message": f"Book '{book.title}' deleted"}
