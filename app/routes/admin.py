from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.auth import get_current_user
from app.schemas import StatsResponse
from sqlalchemy import text

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/dashboard", response_model=StatsResponse)
async def admin_dashboard(current_user = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")

    # Общее число пользователей
    result = await db.execute(text("SELECT COUNT(*) FROM users"))
    total_users = result.scalar()

    # Общее число задач
    result = await db.execute(text("SELECT COUNT(*) FROM todos"))
    total_todos = result.scalar()

    # Последние 10 задач
    result = await db.execute(text("""
        SELECT t.id, t.title, t.completed, t.created_at, u.username
        FROM todos t
        JOIN users u ON t.user_id = u.id
        ORDER BY t.created_at DESC
        LIMIT 10
    """))
    recent_todos = [
        {
            "id": r.id,
            "title": r.title,
            "completed": r.completed,
            "created_at": r.created_at.isoformat(),
            "username": r.username
        } for r in result.fetchall()
    ]

    return {
        "total_users": total_users,
        "total_todos": total_todos,
        "recent_todos": recent_todos
    }

@router.delete("/todos/{todo_id}")
async def admin_delete_todo(todo_id: int, current_user = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")

    result = await db.execute(text("DELETE FROM todos WHERE id = :id"), {"id": todo_id})
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    await db.commit()
    return {"detail": "Task deleted"}

@router.post("/users/{user_id}/ban")
async def ban_user(user_id: int, current_user = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")

    result = await db.execute(
        text("UPDATE users SET is_active = FALSE WHERE id = :id AND id != :current_id"),
        {"id": user_id, "current_id": current_user.id}
    )
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="User not found or you cannot ban yourself")
    await db.commit()
    return {"detail": f"User {user_id} banned"}