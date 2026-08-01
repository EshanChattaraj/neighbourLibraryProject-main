from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: dict, db: Session = Depends(get_db)) -> dict:
    service = AuthService(db)
    try:
        user = service.register_user(payload["username"], payload["email"], payload["password"], payload.get("role", "librarian"))
        return {"id": user.id, "username": user.username, "email": user.email, "role": user.role.name}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/login")
def login(payload: dict, db: Session = Depends(get_db)) -> dict:
    service = AuthService(db)
    try:
        user = service.authenticate_user(payload["username"], payload["password"])
        access_token, refresh_token = service.create_tokens(user)
        return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


@router.post("/refresh")
def refresh(payload: dict, db: Session = Depends(get_db)) -> dict:
    service = AuthService(db)
    try:
        access_token, refresh_token = service.refresh_access(payload["refresh_token"])
        return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


@router.post("/logout")
def logout(payload: dict, db: Session = Depends(get_db)) -> dict:
    service = AuthService(db)
    service.revoke_refresh(payload["refresh_token"])
    return {"status": "logged_out"}
