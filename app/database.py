from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# This is the path to your database file inside the container.
# SQLite stores everything in a single file — bookstore.db
DATABASE_URL = "sqlite:///./data/bookstore.db"

# The engine is the actual connection to the database
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # needed for SQLite only
)

# A session is like a "conversation" with the database.
# We open one per request, use it, then close it.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# Base class that all our database models will inherit from
class Base(DeclarativeBase):
    pass


# This function gives each API request its own database session,
# then closes it cleanly when the request is done.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
