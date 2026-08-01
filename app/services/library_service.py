from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
from sqlalchemy.orm import Session
from app.models.book import Book
from app.models.member import Member
from app.models.borrowing import Borrowing
from app.models.reservation import Reservation
from app.repositories.author_repository import AuthorRepository
from app.repositories.book_repository import BookRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.borrowing_repository import BorrowingRepository
from app.repositories.member_history_repository import MemberHistoryRepository
from app.repositories.member_repository import MemberRepository
from app.repositories.reservation_repository import ReservationRepository


class LibraryService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.book_repository = BookRepository(db)
        self.member_repository = MemberRepository(db)
        self.borrowing_repository = BorrowingRepository(db)
        self.member_history_repository = MemberHistoryRepository(db)
        self.author_repository = AuthorRepository(db)
        self.category_repository = CategoryRepository(db)
        self.reservation_repository = ReservationRepository(db)

    def _resolve_authors(self, authors: list[str]) -> list["Author"]:
        return [self.author_repository.get_or_create(name.strip()) for name in authors if name.strip()]

    def _resolve_categories(self, categories: list[str]) -> list["Category"]:
        return [self.category_repository.get_or_create(name.strip()) for name in categories if name.strip()]

    def _expire_reservations(self) -> None:
        expired_reservations = self.reservation_repository.expire_reservations(datetime.utcnow())
        for reservation in expired_reservations:
            book = self.book_repository.get_by_id(reservation.book_id)
            if book and not self.db.query(Borrowing).filter(Borrowing.book_id == book.id, Borrowing.is_returned.is_(False)).count():
                active_reservations = self.reservation_repository.get_active_by_book(book.id)
                if not active_reservations:
                    book.is_available = True
                    self.book_repository.update(book)

    def _active_borrowings_count(self, member_id: int) -> int:
        return (
            self.db.query(Borrowing)
            .filter(Borrowing.member_id == member_id, Borrowing.is_returned.is_(False))
            .count()
        )

    def _next_active_reservation(self, book_id: int) -> Optional["Reservation"]:
        reservations = self.reservation_repository.get_active_by_book(book_id)
        return reservations[0] if reservations else None

    def _allow_borrow_by_reservation(self, member_id: int, book: Book) -> bool:
        reservation = self._next_active_reservation(book.id)
        if reservation and reservation.member_id == member_id:
            return True
        return False

    def _book_is_available_for_member(self, member_id: int, book: Book) -> bool:
        reservation = self._next_active_reservation(book.id)
        if reservation is None:
            return book.is_available
        return reservation.member_id == member_id

    def _finalize_reservation_if_present(self, member_id: int, book: Book) -> None:
        reservation = self._next_active_reservation(book.id)
        if reservation and reservation.member_id == member_id:
            reservation.fulfilled_at = datetime.utcnow()
            reservation.is_active = False
            self.reservation_repository.update(reservation)

    def _update_book_availability_after_return(self, book: Book) -> None:
        active_reservation = self._next_active_reservation(book.id)
        book.is_available = active_reservation is None
        self.book_repository.update(book)

    def create_book(
        self,
        title: str,
        authors: list[str],
        categories: list[str],
        isbn: str,
        published_year: int | None,
        is_available: bool = True,
    ) -> Book:
        if self.book_repository.get_by_isbn(isbn):
            raise ValueError("ISBN already exists")

        book = Book(
            title=title,
            isbn=isbn,
            published_year=published_year,
            is_available=is_available,
        )
        book.authors = self._resolve_authors(authors)
        book.categories = self._resolve_categories(categories)
        return self.book_repository.create(book)

    def update_book(
        self,
        book_id: int,
        title: str,
        authors: list[str],
        categories: list[str],
        isbn: str,
        published_year: int | None,
        is_available: bool = True,
    ) -> Book:
        existing = self.book_repository.get_by_id(book_id)
        if not existing:
            raise ValueError("Book not found")
        if existing.isbn != isbn and self.book_repository.get_by_isbn(isbn):
            raise ValueError("ISBN already exists")

        existing.title = title
        existing.isbn = isbn
        existing.published_year = published_year
        existing.is_available = is_available
        existing.authors = self._resolve_authors(authors)
        existing.categories = self._resolve_categories(categories)
        return self.book_repository.update(existing)

    def delete_book(self, book_id: int) -> None:
        existing = self.book_repository.get_by_id(book_id)
        if not existing:
            raise ValueError("Book not found")
        self.book_repository.delete(existing)

    def upload_book_cover(self, book_id: int, cover_image: "UploadFile") -> Book:
        existing = self.book_repository.get_by_id(book_id)
        if not existing:
            raise ValueError("Book not found")

        suffix = Path(cover_image.filename).suffix.lower()
        if suffix not in {".jpg", ".jpeg", ".png", ".gif"}:
            raise ValueError("Cover image must be a JPG, PNG, or GIF file")

        base_path = Path(__file__).resolve().parents[1].parents[0] / "static" / "book_covers"
        base_path.mkdir(parents=True, exist_ok=True)
        filename = f"book_{book_id}{suffix}"
        target_path = base_path / filename

        with target_path.open("wb") as file_buffer:
            file_buffer.write(cover_image.file.read())

        existing.cover_image_path = f"book_covers/{filename}"
        return self.book_repository.update(existing)

    def create_member(self, full_name: str, email: str, phone: str | None) -> Member:
        if self.member_repository.get_by_email(email):
            raise ValueError("Email already exists")
        member = Member(full_name=full_name, email=email, phone=phone)
        created = self.member_repository.create(member)
        self.member_history_repository.create(created.id, "created", f"Member {created.full_name} created")
        return created

    def update_member(self, member_id: int, full_name: str, email: str, phone: str | None) -> Member:
        existing = self.member_repository.get_by_id(member_id)
        if not existing:
            raise ValueError("Member not found")
        if existing.email != email and self.member_repository.get_by_email(email):
            raise ValueError("Email already exists")
        existing.full_name = full_name
        existing.email = email
        existing.phone = phone
        updated = self.member_repository.update(existing)
        self.member_history_repository.create(updated.id, "updated", f"Member {updated.full_name} updated")
        return updated

    def deactivate_member(self, member_id: int) -> Member:
        existing = self.member_repository.get_by_id(member_id, only_active=True)
        if not existing:
            raise ValueError("Member not found or already inactive")
        deactivated = self.member_repository.deactivate(existing)
        self.member_history_repository.create(deactivated.id, "deactivated", f"Member {deactivated.full_name} deactivated")
        return deactivated

    def list_members(self, page: int = 1, page_size: int = 10, query: str | None = None) -> tuple[list[Member], int]:
        return self.member_repository.get_all(page=page, page_size=page_size, query=query)

    def get_member_history(self, member_id: int) -> list["MemberHistory"]:
        return self.member_history_repository.get_by_member(member_id)

    def borrow_book(self, member_id: int, book_id: int) -> Borrowing:
        self._expire_reservations()
        member = self.member_repository.get_by_id(member_id, only_active=True)
        if not member:
            raise ValueError("Member not active or not found")

        if self._active_borrowings_count(member_id) >= 5:
            raise ValueError("Member borrow limit reached")

        book = self.book_repository.get_by_id(book_id)
        if not book:
            raise ValueError("Book not found")

        if not self._book_is_available_for_member(member_id, book):
            raise ValueError("Book is not available")

        existing_borrowing = (
            self.db.query(Borrowing)
            .filter(Borrowing.member_id == member_id, Borrowing.book_id == book_id, Borrowing.is_returned.is_(False))
            .first()
        )
        if existing_borrowing:
            raise ValueError("Book is already borrowed by this member")

        self._finalize_reservation_if_present(member_id, book)
        book.is_available = False
        self.book_repository.update(book)

        borrowed_at = datetime.utcnow()
        due_date = borrowed_at + timedelta(days=14)
        borrowing = Borrowing(member_id=member_id, book_id=book_id, borrowed_at=borrowed_at, due_date=due_date)
        return self.borrowing_repository.create(borrowing)

    def return_book(self, borrowing_id: int) -> Borrowing:
        borrowing = self.db.query(Borrowing).filter(Borrowing.id == borrowing_id).first()
        if not borrowing:
            raise ValueError("Borrowing record not found")
        if borrowing.is_returned:
            raise ValueError("Book is already returned")
        borrowing.is_returned = True
        borrowing.returned_at = datetime.utcnow()
        returned = self.borrowing_repository.update(borrowing)

        book = self.book_repository.get_by_id(returned.book_id)
        if book:
            self._update_book_availability_after_return(book)

        return returned

    def reserve_book(self, member_id: int, book_id: int) -> "Reservation":
        self._expire_reservations()
        member = self.member_repository.get_by_id(member_id, only_active=True)
        if not member:
            raise ValueError("Member not active or not found")

        book = self.book_repository.get_by_id(book_id)
        if not book:
            raise ValueError("Book not found")

        existing_reservation = [
            reservation
            for reservation in self.reservation_repository.get_active_by_book(book_id)
            if reservation.member_id == member_id
        ]
        if existing_reservation:
            raise ValueError("Member already has an active reservation for this book")

        reserved_at = datetime.utcnow()
        expires_at = reserved_at + timedelta(days=7)
        reservation = self.reservation_repository.create(
            Reservation(member_id=member_id, book_id=book_id, reserved_at=reserved_at, expires_at=expires_at)
        )
        book.is_available = False
        self.book_repository.update(book)
        return reservation

    def list_member_reservations(self, member_id: int) -> list["Reservation"]:
        return self.db.query(Reservation).filter(Reservation.member_id == member_id).all()

    def list_borrowings_for_member(self, member_id: int) -> list[Borrowing]:
        return self.borrowing_repository.get_by_member(member_id)

    def list_books(
        self,
        page: int = 1,
        page_size: int = 10,
        query: str | None = None,
        authors: list[str] | None = None,
        categories: list[str] | None = None,
        available: bool | None = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> tuple[list[Book], int]:
        return self.book_repository.get_all(
            page=page,
            page_size=page_size,
            query=query,
            authors=authors,
            categories=categories,
            available=available,
            sort_by=sort_by,
            sort_order=sort_order,
        )
