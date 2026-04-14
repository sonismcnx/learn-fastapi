from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr

from app.database import get_db
from app import models
from app.auth import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])


class UserCreate(BaseModel):
    username: str
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    model_config = {"from_attributes": True}


@router.post("/register", response_model=UserResponse, status_code=201)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Create a new user account."""
    # Check if email or username already taken
    if (
        db.query(models.UserModel)
        .filter(models.UserModel.email == user_data.email)
        .first()
    ):
        raise HTTPException(status_code=400, detail="Email already registered")
    if (
        db.query(models.UserModel)
        .filter(models.UserModel.username == user_data.username)
        .first()
    ):
        raise HTTPException(status_code=400, detail="Username already taken")

    new_user = models.UserModel(
        username=user_data.username,
        email=user_data.email,
        password=hash_password(user_data.password),  # NEVER store plain text
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)
):
    """Log in with username + password, receive a JWT token."""
    user = (
        db.query(models.UserModel)
        .filter(models.UserModel.username == form_data.username)
        .first()
    )

    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}
