from app.db.session import SessionLocal
from app.services.library_service import LibraryService
from datetime import datetime


def seed():
    db = SessionLocal()
    svc = LibraryService(db)

    books = [
        ("The Neighborhood Library", "9781234567897", 2023, ["Eshan Chattaraj"], ["Community","Management"]),
        ("Modern Lending Systems", "9789876543210", 2024, ["Jane Library"], ["Technology","Library"]),
        ("Neighborhood Reading Habits", "9781112223334", 2022, ["Amira Santos"], ["Lifestyle","Education"]),
        ("Library Design for Cities", "9785556667778", 2021, ["Noah Patel"], ["Architecture","Urban"]),
        ("Digital Lending Strategies", "9784445556661", 2025, ["Sophie Kim"], ["Digital","Business"]),
        ("Book Club Best Practices", "9789998887773", 2020, ["Mia Rivera"], ["Community","Culture"]),
    ]

    created_books = []
    for title, isbn, year, authors, categories in books:
        try:
            b = svc.create_book(title=title, authors=authors, categories=categories, isbn=isbn, published_year=year)
            created_books.append(b)
            print("Created book:", b.id)
        except Exception as e:
            print("Book create skipped/error:", title, e)

    members = [
        ("Eshan Chattaraj", "eshan.member@example.com", "0011"),
        ("Mia Rivera", "mia.rivera@example.com", "0022"),
        ("Noah Patel", "noah.patel@example.com", "0033"),
        ("Sophia Chen", "sophia.chen@example.com", "0044"),
    ]

    created_members = []
    for full_name, email, phone in members:
        try:
            m = svc.create_member(full_name=full_name, email=email, phone=phone)
            created_members.append(m)
            print("Created member:", m.id)
        except Exception as e:
            print("Member create skipped/error:", full_name, e)

    # create borrowings for first 3 members/books
    for i in range(min(3, len(created_members), len(created_books))):
        try:
            br = svc.borrow_book(member_id=created_members[i].id, book_id=created_books[i].id)
            print("Created borrowing:", br.id)
        except Exception as e:
            print("Borrowing skipped/error:", e)

    # create a reservation
    if len(created_members) >= 4 and len(created_books) >= 4:
        try:
            r = svc.reserve_book(member_id=created_members[3].id, book_id=created_books[3].id)
            print("Created reservation:", r.id)
        except Exception as e:
            print("Reservation skipped/error:", e)

    db.close()


if __name__ == '__main__':
    seed()
