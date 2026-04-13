from sqlalchemy import Column, Integer, String, Float, Boolean
from app.database import Base


class BookModel(Base):
    __tablename__ = "books"  # the actual table name in SQLite

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    author = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    in_stock = Column(Boolean, default=True)
