from sqlalchemy.orm import Session
from app.models.borrowing import Borrowing


class BorrowingRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, borrowing: Borrowing) -> Borrowing:
        self.db.add(borrowing)
        self.db.commit()
        self.db.refresh(borrowing)
        return borrowing

    def get_all(self) -> list[Borrowing]:
        return self.db.query(Borrowing).all()

    def get_by_member(self, member_id: int) -> list[Borrowing]:
        return self.db.query(Borrowing).filter(Borrowing.member_id == member_id).all()

    def update(self, borrowing: Borrowing) -> Borrowing:
        self.db.add(borrowing)
        self.db.commit()
        self.db.refresh(borrowing)
        return borrowing
