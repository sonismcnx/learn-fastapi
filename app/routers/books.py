from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from app.database import get_db
from app import models
from app.auth import get_current_user

router = APIRouter(prefix="/books", tags=["Books"])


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


@router.get("", response_model=list[BookResponse])
def list_books(db: Session = Depends(get_db)):
    """Public — anyone can browse books."""
    return db.query(models.BookModel).all()


@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    """Public — anyone can view a single book."""
    book = db.query(models.BookModel).filter(models.BookModel.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@router.post("", response_model=BookResponse, status_code=201)
def create_book(
    book_data: BookCreate,
    db: Session = Depends(get_db),
    current_user: models.UserModel = Depends(get_current_user),  # 🔒 must be logged in
):
    """Protected — only logged-in users can add books."""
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
    current_user: models.UserModel = Depends(get_current_user),  # 🔒
):
    """Protected — only the book's owner can update it."""
    book = db.query(models.BookModel).filter(models.BookModel.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    if book.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="You don't own this book")

    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(book, field, value)
    db.commit()
    db.refresh(book)
    return book


@router.delete("/{book_id}")
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: models.UserModel = Depends(get_current_user),  # 🔒
):
    """Protected — only the book's owner can delete it."""
    book = db.query(models.BookModel).filter(models.BookModel.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    if book.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="You don't own this book")

    db.delete(book)
    db.commit()
    return {"message": f"Book '{book.title}' deleted"}
