from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.core.security import create_access_token, create_refresh_token, hash_password, verify_password
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.repositories.role_repository import RoleRepository
from app.repositories.user_repository import RefreshTokenRepository, UserRepository


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.user_repository = UserRepository(db)
        self.refresh_repository = RefreshTokenRepository(db)
        self.role_repository = RoleRepository(db)

    def register_user(self, username: str, email: str, password: str, role: str = "librarian") -> User:
        if self.user_repository.get_by_username(username):
            raise ValueError("Username already exists")
        if self.user_repository.get_by_email(email):
            raise ValueError("Email already exists")

        role_entity = self.role_repository.get_by_name(role)
        if not role_entity:
            raise ValueError("Invalid role")

        user = User(username=username, email=email, hashed_password=hash_password(password), role_id=role_entity.id)
        return self.user_repository.create(user)

    def authenticate_user(self, username: str, password: str) -> User:
        user = self.user_repository.get_by_username(username)
        if not user or not verify_password(password, user.hashed_password):
            raise ValueError("Invalid credentials")
        return user

    def create_tokens(self, user: User) -> tuple[str, str]:
        access_token = create_access_token(user.email)
        refresh_token = create_refresh_token(user.email)
        expires_at = datetime.utcnow() + timedelta(days=7)
        refresh = RefreshToken(user_id=user.id, token=refresh_token, expires_at=expires_at)
        self.refresh_repository.delete_by_user(user.id)
        self.refresh_repository.create(refresh)
        return access_token, refresh_token

    def refresh_access(self, refresh_token: str) -> tuple[str, str]:
        saved = self.refresh_repository.get_by_token(refresh_token)
        if not saved:
            raise ValueError("Invalid refresh token")
        if saved.expires_at < datetime.utcnow():
            self.refresh_repository.delete(saved)
            raise ValueError("Refresh token expired")
        user = self.user_repository.get_by_id(saved.user_id)
        if not user:
            raise ValueError("Invalid user")
        access_token = create_access_token(user.email)
        return access_token, refresh_token

    def revoke_refresh(self, refresh_token: str) -> None:
        saved = self.refresh_repository.get_by_token(refresh_token)
        if saved:
            self.refresh_repository.delete(saved)
