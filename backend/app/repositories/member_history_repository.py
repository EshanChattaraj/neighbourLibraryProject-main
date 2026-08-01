from sqlalchemy.orm import Session
from app.models.member_history import MemberHistory


class MemberHistoryRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, member_id: int, action: str, note: str | None = None) -> MemberHistory:
        history = MemberHistory(member_id=member_id, action=action, note=note)
        self.db.add(history)
        self.db.commit()
        self.db.refresh(history)
        return history

    def get_by_member(self, member_id: int) -> list[MemberHistory]:
        return (
            self.db.query(MemberHistory)
            .filter(MemberHistory.member_id == member_id)
            .order_by(MemberHistory.created_at.desc())
            .all()
        )
