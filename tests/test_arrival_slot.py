import pytest
from reservations.domain.arrival_slot import ArrivalSlot
from datetime import datetime, timezone


def test_valid_arrival_slot():
    """
    Test that the arrival slot is valid. Valid is the arrival slot that has not microseconds and seconds.
    """
    arrival = ArrivalSlot(datetime(2026, 11, 14, 21, 0))
    assert arrival.starts_at == datetime(2026, 11, 14, 21, 0)


def test_non_zero_second():
    """
    Test that the arrival slot raises ValueError if seconds are given.
    """
    with pytest.raises(ValueError):
        ArrivalSlot(datetime(2026, 11, 14, 21, 0, 45))


def test_non_zero_microsecond():
    """
    Test that the arrival slot raises ValueError if seconds are given.
    """
    with pytest.raises(ValueError, match="ώρα"):
        ArrivalSlot(datetime(2026, 11, 14, 21, 0, 0, 15))


def test_arrival_slot_with_timezone():
    """
    Test that the arrival slot raises ValueError if timezone is given.
    """
    slot = datetime(2026, 11, 14, 21, 0)
    arrival_slot = slot.replace(tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="ζώνη"):
        ArrivalSlot(arrival_slot)