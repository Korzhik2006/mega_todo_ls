from fastapi import FastAPI
from app.routes import auth, todos, admin
from app.database import init_db

app = FastAPI(title="Todo API", docs_url="/")

app.include_router(auth.router)
app.include_router(todos.router)
app.include_router(admin.router)

@app.on_event("startup")
async def startup_event():
    await init_db()

@app.get("/")
def read_root():
    return {"message": "Welcome to Todo API. Visit /docs for documentation."}