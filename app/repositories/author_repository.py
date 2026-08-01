from sqlalchemy.orm import Session
from app.models.author import Author


class AuthorRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_name(self, name: str) -> Author | None:
        return self.db.query(Author).filter(Author.name == name).first()

    def get_or_create(self, name: str) -> Author:
        existing = self.get_by_name(name)
        if existing:
            return existing
        author = Author(name=name)
        self.db.add(author)
        self.db.commit()
        self.db.refresh(author)
        return author
