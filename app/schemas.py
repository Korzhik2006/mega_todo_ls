from pydantic import BaseModel
from typing import Optional

class UserCreate(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None

class TodoUpdate(TodoCreate):
    completed: bool

class TodoResponse(TodoCreate):
    id: int
    completed: bool
    user_id: int
    created_at: str

class StatsResponse(BaseModel):
    total_users: int
    total_todos: int
    recent_todos: list