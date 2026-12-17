from datetime import datetime
from fastapi.testclient import TestClient
from reservations.api.main import app
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.availability import Availability
from reservations.infrastructure.sql_repositories import SqlAvailabilityRepository
from reservations.infrastructure.database.session import get_session


def test_availability_returns_free_seats_for_existing_slot(session):
    """Test that an existing availability returns its number of free seats."""
    slot = ArrivalSlot(datetime(2026, 11, 14, 21, 0))
    availability = Availability(slot, capacity=20, reserved_seats=6)
    SqlAvailabilityRepository(session).save(availability)
    session.commit()
    app.dependency_overrides[get_session] = lambda: session
    client = TestClient(app)

    response = client.get(
        "/availability",
        params={"slot": "2026-11-14T21:00:00"}
    )

    assert response.status_code == 200
    assert response.json() == {"arrival_slot": "2026-11-14T21:00:00", "free_seats": 14}
    app.dependency_overrides.clear()


def test_availability_returns_404_for_unknown_slot(session):
    """Test that an unknown availability returns 404."""
    app.dependency_overrides[get_session] = lambda: session
    client = TestClient(app)

    response = client.get(
        "/availability",
        params={"slot": "2026-11-14T21:00:00"}
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "No availability found for this time."}
    app.dependency_overrides.clear()


def test_availability_returns_422_for_slot_with_seconds(session):
    """Test that a slot with seconds returns 422."""
    app.dependency_overrides[get_session] = lambda: session
    client = TestClient(app)

    response = client.get(
        "/availability",
        params={"slot": "2026-11-14T21:00:30"}
    )

    assert response.status_code == 422
    assert response.json() == {"detail": "Invalid datetime."}
    app.dependency_overrides.clear()