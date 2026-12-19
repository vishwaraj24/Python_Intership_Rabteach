from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from database import Base, engine, get_db
from models import User
from schemas import UserCreate, UserLogin, UserUpdate, UserPublic, Token
from auth import hash_password, verify_password, create_access_token, get_current_user

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(
    title="User Authentication API",
    description="Registration, JWT login, and authenticated user CRUD endpoints.",
    version="1.0.0",
    lifespan=lifespan,
)

@app.get("/", tags=["General"])
def root():
    return {"message": "User Authentication API is running", "docs": "/docs"}

@app.post("/register", response_model=UserPublic, status_code=status.HTTP_201_CREATED, tags=["Authentication"])
def register(payload: UserCreate, db: Session = Depends(get_db)):
    existing = db.scalar(select(User).where(User.email == payload.email))
    if existing:
        raise HTTPException(status_code=409, detail="Email is already registered")

    user = User(
        name=payload.name,
        email=payload.email,
        hashed_password=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@app.post("/login", response_model=Token, tags=["Authentication"])
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email))
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {"access_token": create_access_token(str(user.id)), "token_type": "bearer"}

@app.get("/users/me", response_model=UserPublic, tags=["Users"])
def read_my_profile(current_user: User = Depends(get_current_user)):
    return current_user

@app.get("/users", response_model=list[UserPublic], tags=["Users"])
def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Any authenticated user can view public profile fields; passwords are never returned.
    return db.scalars(select(User).order_by(User.id)).all()

@app.put("/users/me", response_model=UserPublic, tags=["Users"])
def update_my_profile(
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    updates = payload.model_dump(exclude_unset=True)
    if "email" in updates:
        duplicate = db.scalar(
            select(User).where(User.email == updates["email"], User.id != current_user.id)
        )
        if duplicate:
            raise HTTPException(status_code=409, detail="Email is already in use")
    for field, value in updates.items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return current_user

@app.delete("/users/me", status_code=status.HTTP_204_NO_CONTENT, tags=["Users"])
def delete_my_account(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db.delete(current_user)
    db.commit()
    return None
