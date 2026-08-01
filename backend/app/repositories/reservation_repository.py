from datetime import datetime
from sqlalchemy.orm import Session
from app.models.reservation import Reservation


class ReservationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, reservation: Reservation) -> Reservation:
        self.db.add(reservation)
        self.db.commit()
        self.db.refresh(reservation)
        return reservation

    def get_active_by_book(self, book_id: int) -> list[Reservation]:
        return (
            self.db.query(Reservation)
            .filter(Reservation.book_id == book_id, Reservation.is_active)
            .order_by(Reservation.reserved_at)
            .all()
        )

    def get_by_id(self, reservation_id: int) -> Reservation | None:
        return self.db.query(Reservation).filter(Reservation.id == reservation_id).first()

    def update(self, reservation: Reservation) -> Reservation:
        self.db.add(reservation)
        self.db.commit()
        self.db.refresh(reservation)
        return reservation

    def delete(self, reservation: Reservation) -> None:
        self.db.delete(reservation)
        self.db.commit()

    def expire_reservations(self, now: datetime) -> list[Reservation]:
        expired = (
            self.db.query(Reservation)
            .filter(Reservation.expires_at <= now, Reservation.is_active)
            .all()
        )
        for reservation in expired:
            reservation.is_active = False
            self.db.add(reservation)
        self.db.commit()
        return expired
