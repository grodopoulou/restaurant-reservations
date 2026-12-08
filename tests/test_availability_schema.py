from datetime import datetime
from reservations.api.schemas.availability import AvailabilityResponse


def test_availability_response_contains_expected_data():
    """
    Test that the availability response fields retain the expected values.
    """
    slot = datetime(2026, 12, 20, 21, 0)
    free_seats = 20

    response = AvailabilityResponse(
        arrival_slot=slot,
        free_seats=free_seats
    )

    assert response.arrival_slot == datetime(2026, 12, 20, 21, 0)
    assert response.free_seats == 20