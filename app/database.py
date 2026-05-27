import asyncio
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text

DATABASE_URL = "postgresql+asyncpg://todo_user:todo_pass@db:5432/todo_db"

engine = create_async_engine(DATABASE_URL, echo=False, pool_size=5, max_overflow=5)
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

# Инициализация таблиц
async def init_db():
    async with engine.begin() as conn:
        # Проверяем и создаем таблицы
        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password_hash VARCHAR(128) NOT NULL,
                role VARCHAR(10) NOT NULL DEFAULT 'user',
                is_active BOOLEAN DEFAULT TRUE
            )
        """))
        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS todos (
                id SERIAL PRIMARY KEY,
                title VARCHAR(100) NOT NULL,
                description TEXT,
                completed BOOLEAN DEFAULT FALSE,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """))
        # Проверяем наличие админа
        result = await conn.execute(
            text("SELECT * FROM users WHERE username = 'admin'")
        )
        if not result.fetchone():
            await conn.execute(
                text("""
                    INSERT INTO users (username, password_hash, role)
                    VALUES ('admin', 
                            '$2b$12$OuvO9.dvzTQJ3pKqYXZtUuFkGJyWcVn9eHh1wPjB9oJ9LmN7aJ7o6', -- hash от 'admin'
                            'admin')
                """)
            )
        await conn.commit()