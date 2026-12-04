from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from datetime import datetime
from reservations.domain.reservation import Reservation, ReservationStatus
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.guest_count import GuestCount
from reservations.domain.contact_details import ContactDetails
from reservations.domain.availability import Availability
from reservations.application.cancel_reservation import CancelReservation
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
        cancel_reservation = CancelReservation(reservation_repo,availability_repo)
        cancel_reservation.execute(reservation.id)
        session.commit()

    with Session(engine) as session:
        reservation_repo = SqlReservationRepository(session)
        availability_repo = SqlAvailabilityRepository(session)
        loaded_reservation = reservation_repo.get(reservation.id)
        loaded_availability = availability_repo.get(slot)
        assert loaded_reservation.status == ReservationStatus.CANCELLED
        assert loaded_availability.reserved_seats == 0
        assert loaded_availability.capacity == 20