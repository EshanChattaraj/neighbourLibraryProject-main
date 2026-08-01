from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.repositories.user_repository import UserRepository
from app.core.auth import require_role

router = APIRouter(prefix="/users", tags=["users"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("", response_model=list[dict])
def list_users(db: Session = Depends(get_db), current_user=Depends(require_role("admin"))) -> list[dict]:
    repository = UserRepository(db)
    users = repository.get_all()
    return [{"id": user.id, "username": user.username, "email": user.email, "role": user.role.name} for user in users]
