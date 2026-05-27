from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas import UserCreate, Token
from app.auth import get_password_hash, create_access_token
from sqlalchemy import text

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register", response_model=Token)
async def register(user: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("SELECT * FROM users WHERE username = :username"),
        {"username": user.username}
    )
    if result.fetchone():
        raise HTTPException(status_code=400, detail="Username already registered")

    hashed = get_password_hash(user.password)
    await db.execute(
        text("""
            INSERT INTO users (username, password_hash) 
            VALUES (:username, :password_hash)
        """),
        {"username": user.username, "password_hash": hashed}
    )
    await db.commit()

    token = create_access_token(data={"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}

@router.post("/login", response_model=Token)
async def login(user: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("SELECT username, password_hash FROM users WHERE username = :username AND is_active = TRUE"),
        {"username": user.username}
    )
    db_user = result.fetchone()
    if not db_user or not verify_password(user.password, db_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(data={"sub": db_user.username})
    return {"access_token": token, "token_type": "bearer"}