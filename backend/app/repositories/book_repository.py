from sqlalchemy import or_, asc, desc
from sqlalchemy.orm import Session
from app.models.book import Book
from app.models.author import Author
from app.models.category import Category


class BookRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, book: Book) -> Book:
        self.db.add(book)
        self.db.commit()
        self.db.refresh(book)
        return book

    def get_all(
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
        statement = self.db.query(Book)
        if query:
            pattern = f"%{query}%"
            statement = statement.filter(
                or_(
                    Book.title.ilike(pattern),
                    Book.isbn.ilike(pattern),
                    Book.authors.any(Author.name.ilike(pattern)),
                    Book.categories.any(Category.name.ilike(pattern)),
                )
            )
        if authors:
            statement = statement.filter(Book.authors.any(Author.name.in_(authors)))
        if categories:
            statement = statement.filter(Book.categories.any(Category.name.in_(categories)))
        if available is not None:
            statement = statement.filter(Book.is_available == available)

        total = statement.count()

        order_column = {
            "title": Book.title,
            "published_year": Book.published_year,
            "created_at": Book.created_at,
            "is_available": Book.is_available,
        }.get(sort_by, Book.created_at)

        if sort_order.lower() == "asc":
            statement = statement.order_by(asc(order_column))
        else:
            statement = statement.order_by(desc(order_column))

        books = statement.offset((page - 1) * page_size).limit(page_size).all()
        return books, total

    def get_by_id(self, book_id: int) -> Book | None:
        return self.db.query(Book).filter(Book.id == book_id).first()

    def get_by_isbn(self, isbn: str) -> Book | None:
        return self.db.query(Book).filter(Book.isbn == isbn).first()

    def update(self, book: Book) -> Book:
        self.db.add(book)
        self.db.commit()
        self.db.refresh(book)
        return book

    def delete(self, book: Book) -> None:
        self.db.delete(book)
        self.db.commit()
