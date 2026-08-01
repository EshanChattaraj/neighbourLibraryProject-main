from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy import func, or_
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.book import Book
from app.models.member import Member
from app.models.borrowing import Borrowing
from app.models.reservation import Reservation

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/summary")
def dashboard_summary(db: Session = Depends(get_db)) -> dict:
    total_books = db.query(func.count(Book.id)).scalar() or 0
    total_members = db.query(func.count(Member.id)).scalar() or 0
    borrowed_books = db.query(func.count(Borrowing.id)).filter(Borrowing.is_returned.is_(False)).scalar() or 0
    overdue_books = (
        db.query(func.count(Borrowing.id))
        .filter(Borrowing.is_returned.is_(False), Borrowing.due_date < datetime.utcnow())
        .scalar()
        or 0
    )
    active_reservations = db.query(func.count(Reservation.id)).filter(Reservation.is_active.is_(True)).scalar() or 0

    borrowed_per_member = (
        db.query(Member.full_name, func.count(Borrowing.id).label("borrowed_count"))
        .join(Borrowing, Borrowing.member_id == Member.id)
        .filter(Borrowing.is_returned.is_(False))
        .group_by(Member.id)
        .order_by(func.count(Borrowing.id).desc())
        .limit(5)
        .all()
    )

    recent_activity = (
        db.query(Reservation, Member.full_name, Book.title)
        .join(Member, Reservation.member_id == Member.id)
        .join(Book, Reservation.book_id == Book.id)
        .order_by(Reservation.reserved_at.desc())
        .limit(5)
        .all()
    )

    return {
        "statistics": {
            "total_books": total_books,
            "total_members": total_members,
            "borrowed_books": borrowed_books,
            "overdue_books": overdue_books,
            "active_reservations": active_reservations,
        },
        "top_borrowers": [
            {"member": name, "borrowed_count": count} for name, count in borrowed_per_member
        ],
        "recent_activity": [
            {
                "type": "reservation",
                "member": name,
                "book": title,
                "timestamp": reservation.reserved_at,
                "status": "active" if reservation.is_active else "completed",
            }
            for reservation, name, title in recent_activity
        ],
    }
