from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def register_and_login() -> str:
    client.post(
        "/auth/register",
        json={"username": "testuser", "email": "test@example.com", "password": "testpass123", "role": "librarian"},
    )
    login_response = client.post(
        "/auth/login",
        json={"username": "testuser", "password": "testpass123"},
    )
    assert login_response.status_code == 200
    data = login_response.json()
    return data["access_token"]


def test_create_book() -> None:
    token = register_and_login()
    response = client.post(
        "/api/v1/books",
        json={
            "title": "The Hobbit",
            "isbn": "9780547928227",
            "published_year": 1937,
            "authors": ["J.R.R. Tolkien"],
            "categories": ["Fantasy"],
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "The Hobbit"
    assert data["authors"] == ["J.R.R. Tolkien"]
    assert data["categories"] == ["Fantasy"]


def test_borrow_return_reserve_workflow() -> None:
    token = register_and_login()

    member_response = client.post(
        "/api/v1/members",
        json={"full_name": "Jane Reader", "email": "jane@example.com", "phone": "555-1234"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert member_response.status_code == 200
    member_id = member_response.json()["id"]

    book_response = client.post(
        "/api/v1/books",
        json={
            "title": "1984",
            "isbn": "9780451524935",
            "published_year": 1949,
            "authors": ["George Orwell"],
            "categories": ["Dystopian"],
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert book_response.status_code == 200
    book_id = book_response.json()["id"]

    borrow_response = client.post(
        "/api/v1/borrowings",
        json={"member_id": member_id, "book_id": book_id},
    )
    assert borrow_response.status_code == 200
    borrow_data = borrow_response.json()
    assert borrow_data["member_id"] == member_id
    assert borrow_data["book_id"] == book_id
    assert borrow_data["is_returned"] is False
    assert borrow_data["returned_at"] is None
    assert "due_date" in borrow_data

    return_response = client.post(f"/api/v1/borrowings/{borrow_data['id']}/return")
    assert return_response.status_code == 200
    assert return_response.json()["is_returned"] is True

    reserve_response = client.post(
        "/api/v1/borrowings/reserve",
        json={"member_id": member_id, "book_id": book_id},
    )
    assert reserve_response.status_code == 200
    reservation_data = reserve_response.json()
    assert reservation_data["member_id"] == member_id
    assert reservation_data["book_id"] == book_id
    assert reservation_data["is_active"] is True

    reservations_response = client.get(f"/api/v1/borrowings/reservations/member/{member_id}")
    assert reservations_response.status_code == 200
    assert len(reservations_response.json()) == 1


def test_book_search_filters_sort_pagination() -> None:
    token = register_and_login()

    books = [
        {
            "title": "Brave New World",
            "isbn": "9780060850524",
            "published_year": 1932,
            "authors": ["Aldous Huxley"],
            "categories": ["Dystopian"],
        },
        {
            "title": "The Handmaid's Tale",
            "isbn": "9780385490818",
            "published_year": 1985,
            "authors": ["Margaret Atwood"],
            "categories": ["Dystopian"],
        },
        {
            "title": "Fahrenheit 451",
            "isbn": "9781451673319",
            "published_year": 1953,
            "authors": ["Ray Bradbury"],
            "categories": ["Science Fiction"],
        },
    ]

    for book in books:
        response = client.post(
            "/api/v1/books",
            json=book,
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200

    response = client.get(
        "/api/v1/books?query=Dystopian&authors=Aldous+Huxley&authors=Margaret+Atwood&sort_by=title&sort_order=asc&page=1&page_size=2",
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    assert len(data["books"]) == 2
    assert data["books"][0]["title"] == "Brave New World"
    assert data["books"][1]["title"] == "The Handmaid's Tale"
