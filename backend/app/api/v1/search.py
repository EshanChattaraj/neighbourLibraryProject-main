from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.book import Book
from app.models.member import Member
from app.repositories.book_repository import BookRepository
from app.repositories.member_repository import MemberRepository

router = APIRouter(prefix="/search", tags=["search"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/global")
def global_search(
    query: Annotated[str, Query(min_length=1)],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 10,
    sort_by: Annotated[str, Query()] = "created_at",
    sort_order: Annotated[str, Query()] = "desc",
    db: Session = Depends(get_db),
):
    book_repo = BookRepository(db)
    member_repo = MemberRepository(db)

    books, books_total = book_repo.get_all(page=page, page_size=page_size, query=query, sort_by=sort_by, sort_order=sort_order)
    members, members_total = member_repo.get_all(page=page, page_size=page_size, query=query, status="active", sort_by=sort_by, sort_order=sort_order)

    return {
        "books": [
            {
                "id": book.id,
                "title": book.title,
                "isbn": book.isbn,
                "authors": [author.name for author in book.authors],
                "categories": [category.name for category in book.categories],
                "is_available": book.is_available,
            }
            for book in books
        ],
        "members": [
            {
                "id": member.id,
                "full_name": member.full_name,
                "email": member.email,
                "is_active": member.is_active,
            }
            for member in members
        ],
        "books_total": books_total,
        "members_total": members_total,
        "page": page,
        "page_size": page_size,
    }
