import pytest
from pydantic import ValidationError
from datetime import datetime
from reservations.api.schemas.reservation import CreateReservationRequest, ReservationResponse


def test_create_reservation_request_contains_expected_data():
    """
    Test that the create reservation request fields retain the expected values.
    """
    slot = datetime(2026, 12, 20, 21, 0)

    request = CreateReservationRequest(
        surname="Παπαδοπούλου",
        firstname="Μαρία",
        email="papadopoulou@example.com",
        phone="6979999999",
        guest_count=5,
        arrival_slot=slot,
    )

    assert request.surname == "Παπαδοπούλου"
    assert request.firstname == "Μαρία"
    assert request.email == "papadopoulou@example.com"
    assert request.phone == "6979999999"
    assert request.guest_count == 5
    assert request.arrival_slot == datetime(2026, 12, 20, 21, 0)


def test_create_reservation_request_rejects_text_as_guest_count():
    """
    Test that the create reservation request rejects a price that is not a number.
    """
    with pytest.raises(ValidationError):
        CreateReservationRequest(
            surname="Παπαδοπούλου",
            firstname="Μαρία",
            email="papadopoulou@example.com",
            phone="6979999999",
            guest_count="five",
            arrival_slot=datetime(2026, 12, 20, 21, 0),
        )


def test_create_reservation_request_rejects_missing_email():
    """
    Test that the create reservation request rejects a request without an email.
    """
    with pytest.raises(ValidationError):
        CreateReservationRequest(
            surname="Παπαδοπούλου",
            firstname="Μαρία",
            phone="6979999999",
            guest_count=5,
            arrival_slot=datetime(2026, 12, 20, 21, 0),
        )


def test_reservation_response_contains_expected_data():
    """Test that the reservation response fields retain the expected values."""
    response = ReservationResponse(
        id="123e4567-e89b-12d3-a456-426614174000",
        surname="Παπαδοπούλου",
        firstname="Μαρία",
        guest_count=5,
        arrival_slot=datetime(2026, 12, 20, 21, 0),
        status="CONFIRMED",
    )

    assert response.id == "123e4567-e89b-12d3-a456-426614174000"
    assert response.surname == "Παπαδοπούλου"
    assert response.firstname == "Μαρία"
    assert response.guest_count == 5
    assert response.arrival_slot == datetime(2026, 12, 20, 21, 0)
    assert response.status == "CONFIRMED"