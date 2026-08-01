from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.borrowing import Borrowing
from app.schemas.borrowing import (
    BorrowBookRequest,
    BorrowingRead,
    ReservationRead,
    ReservationRequest,
)
from app.services.library_service import LibraryService

router = APIRouter(prefix="/borrowings", tags=["borrowings"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("", response_model=BorrowingRead)
def borrow_book(payload: BorrowBookRequest, db: Session = Depends(get_db)) -> BorrowingRead:
    service = LibraryService(db)
    try:
        borrowing = service.borrow_book(payload.member_id, payload.book_id)
        return borrowing
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/{borrowing_id}/return", response_model=BorrowingRead)
def return_book(borrowing_id: int, db: Session = Depends(get_db)) -> BorrowingRead:
    service = LibraryService(db)
    try:
        borrowing = service.return_book(borrowing_id)
        return borrowing
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/member/{member_id}", response_model=list[BorrowingRead])
def borrowings_for_member(member_id: int, db: Session = Depends(get_db)) -> list[BorrowingRead]:
    service = LibraryService(db)
    borrowings = service.list_borrowings_for_member(member_id)
    return borrowings


@router.get("", response_model=list[BorrowingRead])
def list_borrowings(db: Session = Depends(get_db)) -> list[BorrowingRead]:
    service = LibraryService(db)
    return service.borrowing_repository.get_all()


@router.get("/all", response_model=list[BorrowingRead])
def list_all_borrowings(db: Session = Depends(get_db)) -> list[BorrowingRead]:
    service = LibraryService(db)
    return service.borrowing_repository.get_all()


@router.get("/overdue", response_model=list[BorrowingRead])
def list_overdue_borrowings(db: Session = Depends(get_db)) -> list[BorrowingRead]:
    now = datetime.utcnow()
    borrowings = db.query(Borrowing).filter(Borrowing.is_returned.is_(False), Borrowing.due_date < now).all()
    return borrowings


@router.post("/reserve", response_model=ReservationRead)
def reserve_book(payload: ReservationRequest, db: Session = Depends(get_db)) -> ReservationRead:
    service = LibraryService(db)
    try:
        reservation = service.reserve_book(payload.member_id, payload.book_id)
        return reservation
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/reservations/member/{member_id}", response_model=list[ReservationRead])
def reservations_for_member(member_id: int, db: Session = Depends(get_db)) -> list[ReservationRead]:
    service = LibraryService(db)
    return service.list_member_reservations(member_id)
