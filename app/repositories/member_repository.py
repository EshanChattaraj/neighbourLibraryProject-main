from sqlalchemy import or_, asc, desc
from sqlalchemy.orm import Session
from app.models.member import Member


class MemberRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, member: Member) -> Member:
        self.db.add(member)
        self.db.commit()
        self.db.refresh(member)
        return member

    def get_all(
        self,
        page: int = 1,
        page_size: int = 10,
        query: str | None = None,
        status: str | None = "active",
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> tuple[list[Member], int]:
        statement = self.db.query(Member)
        if status == "active":
            statement = statement.filter(Member.is_active)
        elif status == "inactive":
            statement = statement.filter(Member.is_active.is_(False))
        if query:
            pattern = f"%{query}%"
            statement = statement.filter(
                or_(
                    Member.full_name.ilike(pattern),
                    Member.email.ilike(pattern),
                    Member.phone.ilike(pattern),
                )
            )
        total = statement.count()

        order_column = {
            "full_name": Member.full_name,
            "email": Member.email,
            "created_at": Member.created_at,
        }.get(sort_by, Member.created_at)

        if sort_order.lower() == "asc":
            statement = statement.order_by(asc(order_column))
        else:
            statement = statement.order_by(desc(order_column))

        members = (
            statement.offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return members, total

    def get_by_id(self, member_id: int, only_active: bool = False) -> Member | None:
        query = self.db.query(Member).filter(Member.id == member_id)
        if only_active:
            query = query.filter(Member.is_active)
        return query.first()

    def get_by_email(self, email: str) -> Member | None:
        return self.db.query(Member).filter(Member.email == email).first()

    def update(self, member: Member) -> Member:
        self.db.add(member)
        self.db.commit()
        self.db.refresh(member)
        return member

    def deactivate(self, member: Member) -> Member:
        member.is_active = False
        return self.update(member)
