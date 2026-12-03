from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from datetime import datetime
from uuid import uuid4
import pytest
from reservations.domain.reservation import Reservation, ReservationStatus
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.guest_count import GuestCount
from reservations.domain.contact_details import ContactDetails
from reservations.infrastructure.orm import Base
from reservations.infrastructure.sql_repositories import SqlReservationRepository
from reservations.domain.errors import UnknownReservationError


def my_reservation():
    return Reservation(ContactDetails("Παπαδοπούλου", "Μαρία", "papadopoulou@example.com", "6979999999"), GuestCount(4), ArrivalSlot(datetime(2026, 11, 14, 21, 0)))


def test_added_reservation_is_read_back_from_database():
    """
    Test that a reservation added through the repository is read back by a new repository.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    reservation = my_reservation()

    with Session(engine) as session:
        repository = SqlReservationRepository(session)
        repository.add(reservation)
        session.commit()

    with Session(engine) as session:
        repository = SqlReservationRepository(session)
        loaded = repository.get(reservation.id)
        assert isinstance(loaded, Reservation)
        assert loaded.id == reservation.id
        assert loaded.contact.surname == "Παπαδοπούλου"
        assert loaded.contact.firstname == "Μαρία"
        assert loaded.contact.email == "papadopoulou@example.com"
        assert loaded.contact.phone == "6979999999"
        assert loaded.guest_count.value == 4
        assert loaded.arrival_slot.starts_at == datetime(2026, 11, 14, 21, 0)
        assert loaded.status == ReservationStatus.CONFIRMED


def test_get_returns_none_for_unknown_id():
    """
    Test that an unknown id returns None.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        repository = SqlReservationRepository(session)
        loaded = repository.get(uuid4())
        assert loaded is None


def test_saved_cancelled_reservation_is_read_back_as_cancelled():
    """
    Test that a cancelled reservation is read back from the database as cancelled. 
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    reservation = my_reservation()
    
    with Session(engine) as session:
        repository = SqlReservationRepository(session)
        repository.add(reservation)
        session.commit()
    
    with Session(engine) as session:
        repository = SqlReservationRepository(session)
        loaded = repository.get(reservation.id)
        loaded.cancel()
        repository.save(loaded)
        session.commit()

    with Session(engine) as session:
        repository = SqlReservationRepository(session)
        loaded = repository.get(reservation.id)
        assert loaded.status == ReservationStatus.CANCELLED


def test_save_raises_for_unknown_reservation():
    """
    Test that saving an unknown reservation raises an UnknownReservationError.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    reservation = my_reservation()

    with Session(engine) as session:
        repository = SqlReservationRepository(session)
        with pytest.raises(UnknownReservationError):
            repository.save(reservation)
        loaded = repository.get(reservation.id)
        assert loaded is None