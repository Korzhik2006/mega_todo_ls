from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.auth import get_current_user
from app.schemas import TodoCreate, TodoUpdate, TodoResponse
from app.utils import isoformat
from sqlalchemy import text

router = APIRouter(prefix="/todos", tags=["Todos"])

@router.get("/", response_model=list[TodoResponse])
async def get_todos(current_user = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("SELECT id, title, description, completed, user_id, created_at FROM todos WHERE user_id = :user_id"),
        {"user_id": current_user.id}
    )
    todos = result.fetchall()
    return [
        TodoResponse(
            id=t.id,
            title=t.title,
            description=t.description,
            completed=t.completed,
            user_id=t.user_id,
            created_at=isoformat(t.created_at)
        ) for t in todos
    ]

@router.post("/", response_model=TodoResponse)
async def create_todo(todo: TodoCreate, current_user = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("""
            INSERT INTO todos (title, description, completed, user_id)
            VALUES (:title, :description, FALSE, :user_id)
            RETURNING id, title, description, completed, user_id, created_at
        """),
        {
            "title": todo.title,
            "description": todo.description,
            "user_id": current_user.id
        }
    )
    new_todo = result.fetchone()
    await db.commit()
    return TodoResponse(
        id=new_todo.id,
        title=new_todo.title,
        description=new_todo.description,
        completed=new_todo.completed,
        user_id=new_todo.user_id,
        created_at=isoformat(new_todo.created_at)
    )

@router.put("/{todo_id}", response_model=TodoResponse)
async def update_todo(todo_id: int, todo: TodoUpdate, current_user = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("""
            UPDATE todos SET title = :title, description = :description, completed = :completed
            WHERE id = :id AND user_id = :user_id
            RETURNING id, title, description, completed, user_id, created_at
        """),
        {
            "id": todo_id,
            "title": todo.title,
            "description": todo.description,
            "completed": todo.completed,
            "user_id": current_user.id
        }
    )
    updated = result.fetchone()
    if not updated:
        raise HTTPException(status_code=404, detail="Todo not found or not owned")
    await db.commit()
    return TodoResponse(
        id=updated.id,
        title=updated.title,
        description=updated.description,
        completed=updated.completed,
        user_id=updated.user_id,
        created_at=isoformat(updated.created_at)
    )

@router.delete("/{todo_id}")
async def delete_todo(todo_id: int, current_user = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("DELETE FROM todos WHERE id = :id AND user_id = :user_id"),
        {"id": todo_id, "user_id": current_user.id}
    )
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Todo not found or not owned")
    await db.commit()
    return {"detail": "Todo deleted"}