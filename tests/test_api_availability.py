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