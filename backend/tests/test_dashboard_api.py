from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_dashboard_summary_counts() -> None:
    response = client.get("/api/v1/dashboard/summary")
    assert response.status_code == 200
    data = response.json()
    assert "statistics" in data
    assert "total_books" in data["statistics"]
    assert "total_members" in data["statistics"]
    assert "borrowed_books" in data["statistics"]
    assert "overdue_books" in data["statistics"]
    assert "active_reservations" in data["statistics"]
    assert isinstance(data["statistics"]["total_books"], int)
    assert isinstance(data["statistics"]["total_members"], int)
    assert isinstance(data["statistics"]["borrowed_books"], int)
    assert isinstance(data["statistics"]["overdue_books"], int)
    assert isinstance(data["statistics"]["active_reservations"], int)
