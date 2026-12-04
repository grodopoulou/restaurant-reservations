from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from datetime import datetime
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.guest_count import GuestCount
from reservations.domain.availability import Availability
from reservations.infrastructure.orm import Base
from reservations.infrastructure.sql_repositories import SqlAvailabilityRepository


def test_get_returns_none_for_unknown_slot():
    """Test that an unknown arrival slot returns None."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        repository = SqlAvailabilityRepository(session)
        loaded = repository.get(ArrivalSlot(datetime(2026, 11, 14, 21, 0)))
        assert loaded is None


def test_saved_new_availability_is_read_back_from_database():
    """
    Test that an availability added through the repository is read back by a new repository.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    slot = ArrivalSlot(datetime(2026, 11, 14, 21, 0))
    availability = Availability(slot, capacity=20, reserved_seats=6)

    with Session(engine) as session:
        repository = SqlAvailabilityRepository(session)
        repository.save(availability)
        session.commit()

    with Session(engine) as session:
        repository = SqlAvailabilityRepository(session)
        loaded = repository.get(slot)
        assert isinstance(loaded, Availability)
        assert loaded.arrival_slot.starts_at == datetime(2026, 11, 14, 21, 0)
        assert loaded.capacity == 20
        assert loaded.reserved_seats == 6


def test_saving_existing_availability_updates_it():
    """
    Test that an availability added through the repository can be updated.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    slot = ArrivalSlot(datetime(2026, 11, 14, 21, 0))
    availability = Availability(slot, capacity=20, reserved_seats=6)
    
    with Session(engine) as session:
        repository = SqlAvailabilityRepository(session)
        repository.save(availability)
        session.commit()

    with Session(engine) as session:
        repository = SqlAvailabilityRepository(session)
        loaded = repository.get(slot)
        loaded.reserve(GuestCount(4))
        repository.save(loaded)
        session.commit()

    with Session(engine) as session:
        repository = SqlAvailabilityRepository(session)
        loaded = repository.get(slot)
        assert loaded.capacity == 20
        assert loaded.reserved_seats == 10