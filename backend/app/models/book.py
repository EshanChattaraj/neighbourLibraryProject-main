from datetime import datetime
from sqlalchemy import String, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from app.models.book_associations import book_authors, book_categories


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    isbn: Mapped[str] = mapped_column(String(20), nullable=False, unique=True, index=True)
    published_year: Mapped[int | None] = mapped_column(nullable=True, index=True)
    is_available: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)
    cover_image_path: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, onupdate=datetime.utcnow)
    authors: Mapped[list["Author"]] = relationship("Author", secondary=book_authors, back_populates="books")
    categories: Mapped[list["Category"]] = relationship("Category", secondary=book_categories, back_populates="books")
    borrowings: Mapped[list["Borrowing"]] = relationship("Borrowing", back_populates="book", cascade="all, delete-orphan")
    reservations: Mapped[list["Reservation"]] = relationship("Reservation", back_populates="book", cascade="all, delete-orphan")

    @property
    def cover_image_url(self) -> str | None:
        return f"/static/{self.cover_image_path}" if self.cover_image_path else None
