from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from datetime import datetime
import pytest
from reservations.domain.reservation import Reservation, ReservationStatus
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.guest_count import GuestCount
from reservations.domain.contact_details import ContactDetails
from reservations.domain.availability import Availability
from reservations.application.cancel_reservation import CancelReservation
from reservations.application.errors import SlotNotAvailableError
from reservations.infrastructure.orm import Base
from reservations.infrastructure.sql_repositories import SqlReservationRepository,SqlAvailabilityRepository


def my_reservation():
    slot = ArrivalSlot(datetime(2026, 11, 14, 21, 0))
    return Reservation(ContactDetails("Παπαδοπούλου", "Μαρία", "papadopoulou@example.com", "6979999999"), GuestCount(4), slot)


def test_cancel_reservation_saves_reservation_and_availability_in_one_commit():
    """
    Test that cancelling a reservation updates the reservation and availability in one commit.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    slot = ArrivalSlot(datetime(2026, 11, 14, 21, 0))
    availability = Availability(slot, capacity=20, reserved_seats=4)
    reservation = my_reservation()

    with Session(engine) as session:
        reservation_repo = SqlReservationRepository(session)
        availability_repo = SqlAvailabilityRepository(session)
        reservation_repo.add(reservation)
        availability_repo.save(availability)
        session.commit()

    with Session(engine) as session:
        reservation_repo = SqlReservationRepository(session)
        availability_repo = SqlAvailabilityRepository(session)
        cancel_reservation = CancelReservation(reservation_repo, availability_repo)
        cancel_reservation.execute(reservation.id, reservation.contact.surname)
        session.commit()

    with Session(engine) as session:
        reservation_repo = SqlReservationRepository(session)
        availability_repo = SqlAvailabilityRepository(session)
        loaded_reservation = reservation_repo.get(reservation.id)
        loaded_availability = availability_repo.get(slot)
        assert loaded_reservation.status == ReservationStatus.CANCELLED
        assert loaded_availability.reserved_seats == 0
        assert loaded_availability.capacity == 20


def test_cancel_reservation_without_availability_leaves_reservation_confirmed():
    """Test that cancelling a reservation without availability does not change the reservation."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    reservation = my_reservation()

    with Session(engine) as session:
        reservation_repo = SqlReservationRepository(session)
        reservation_repo.add(reservation)
        session.commit()

    with Session(engine) as session:
        reservation_repo = SqlReservationRepository(session)
        availability_repo = SqlAvailabilityRepository(session)
        cancel_reservation = CancelReservation(reservation_repo, availability_repo)
        with pytest.raises(SlotNotAvailableError):
            cancel_reservation.execute(
                reservation.id, reservation.contact.surname
            )

    with Session(engine) as session:
        reservation_repo = SqlReservationRepository(session)
        loaded_reservation = reservation_repo.get(reservation.id)
        assert loaded_reservation.status == ReservationStatus.CONFIRMED