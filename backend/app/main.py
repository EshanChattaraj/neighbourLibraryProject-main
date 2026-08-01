from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from app.api.v1 import auth, books, borrowings, dashboard, health, members, search, users
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.repositories.role_repository import RoleRepository

app = FastAPI(title="Neighborhood Library Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:3000",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

static_dir = Path(__file__).resolve().parents[1] / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(books.router, prefix="/api/v1")
app.include_router(members.router, prefix="/api/v1")
app.include_router(borrowings.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")
app.include_router(search.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")

try:
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        role_repo = RoleRepository(db)
        for role_name in ["admin", "librarian"]:
            if not role_repo.get_by_name(role_name):
                role_repo.create(role_name)
    finally:
        db.close()
except Exception:
    pass

@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "Neighborhood Library Service API"}
