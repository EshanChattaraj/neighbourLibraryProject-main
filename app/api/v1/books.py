from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.schemas.book import BookCreate, BookRead, BookUpdate, PaginatedBooksResponse
from app.services.library_service import LibraryService

router = APIRouter(prefix="/books", tags=["books"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def serialize_book(book: "Book") -> dict:
    return {
        "id": book.id,
        "title": book.title,
        "isbn": book.isbn,
        "published_year": book.published_year,
        "authors": [author.name for author in book.authors],
        "categories": [category.name for category in book.categories],
        "is_available": book.is_available,
        "cover_image_url": book.cover_image_url,
        "created_at": book.created_at,
        "updated_at": book.updated_at,
    }


@router.post("", response_model=BookRead)
def create_book(payload: BookCreate, db: Session = Depends(get_db)) -> dict:
    service = LibraryService(db)
    try:
        book = service.create_book(
            title=payload.title,
            authors=payload.authors,
            categories=payload.categories,
            isbn=payload.isbn,
            published_year=payload.published_year,
            is_available=payload.is_available,
        )
        return serialize_book(book)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("", response_model=PaginatedBooksResponse)
def list_books(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 10,
    query: str | None = None,
    authors: Annotated[list[str] | None, Query()] = None,
    categories: Annotated[list[str] | None, Query()] = None,
    available: bool | None = None,
    sort_by: Annotated[str, Query()] = "created_at",
    sort_order: Annotated[str, Query()] = "desc",
    db: Session = Depends(get_db),
) -> dict:
    service = LibraryService(db)
    books, total = service.list_books(
        page=page,
        page_size=page_size,
        query=query,
        authors=authors,
        categories=categories,
        available=available,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return {
        "books": [serialize_book(book) for book in books],
        "total": total,
        "page": page,
        "page_size": page_size,
        "sort_by": sort_by,
        "sort_order": sort_order,
        "query": query,
        "authors": authors,
        "categories": categories,
        "available": available,
    }


@router.get("/{book_id}", response_model=BookRead)
def get_book(book_id: int, db: Session = Depends(get_db)) -> dict:
    service = LibraryService(db)
    book = service.book_repository.get_by_id(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return serialize_book(book)


@router.put("/{book_id}", response_model=BookRead)
def update_book(book_id: int, payload: BookUpdate, db: Session = Depends(get_db)) -> dict:
    service = LibraryService(db)
    try:
        book = service.update_book(
            book_id=book_id,
            title=payload.title,
            authors=payload.authors,
            categories=payload.categories,
            isbn=payload.isbn,
            published_year=payload.published_year,
            is_available=payload.is_available,
        )
        return serialize_book(book)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.delete("/{book_id}", response_model=dict)
def delete_book(book_id: int, db: Session = Depends(get_db)) -> dict:
    service = LibraryService(db)
    try:
        service.delete_book(book_id)
        return {"detail": "Book deleted"}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{book_id}/cover", response_model=BookRead)
def upload_book_cover(book_id: int, cover_image: UploadFile = File(...), db: Session = Depends(get_db)) -> dict:
    service = LibraryService(db)
    try:
        book = service.upload_book_cover(book_id, cover_image)
        return serialize_book(book)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
