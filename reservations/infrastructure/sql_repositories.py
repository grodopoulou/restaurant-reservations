from sqlalchemy.orm import Session
from uuid import UUID
from reservations.domain.reservation import Reservation
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.availability import Availability
from reservations.domain.repositories import ReservationRepository, AvailabilityRepository
from reservations.infrastructure.orm import ReservationRecord, AvailabilityRecord
from reservations.infrastructure.mappers import reservation_to_record, record_to_reservation, availability_to_record, record_to_availability
from reservations.domain.errors import UnknownReservationError


class SqlReservationRepository(ReservationRepository):
    """Saves reservations in an SQL database through a SQLAlchemy session."""

    def __init__(self, session: Session):
        """
        Initializes the repository.

        Parameters:
            session (Session): the session used to read and write records.
        """
        self.session = session

    def add(self, reservation: Reservation) -> None:
        """Convert a Reservation to a record and add it to the session."""
        record = reservation_to_record(reservation)
        self.session.add(record)

    def get(self, reservation_id: UUID) -> Reservation | None:
        """Return the Reservation with the given id, or None if it does not exist."""
        record = self.session.get(ReservationRecord, reservation_id)
        if record is None:
            return None
        return record_to_reservation(record)

    def save(self, reservation: Reservation) -> None:
        """Update the stored record of an existing Reservation"""
        record = self.session.get(ReservationRecord, reservation.id)
        if record is None:
            raise UnknownReservationError("Η κράτηση δεν υπάρχει.")
        new_values = reservation_to_record(reservation)
        record.surname = new_values.surname
        record.firstname = new_values.firstname
        record.email = new_values.email
        record.phone = new_values.phone
        record.arrival_slot = new_values.arrival_slot
        record.guest_count = new_values.guest_count
        record.status = new_values.status


class SqlAvailabilityRepository(AvailabilityRepository):
    """Saves availability in an SQL database through a SQLAlchemy session."""

    def __init__(self, session: Session):
        """
        Initializes the repository.

        Parameters:
            session (Session): the session used to read and write records.
        """
        self.session = session

    def get(self, arrival_slot: ArrivalSlot) -> Availability | None:
        """Return the Availability with the given arrival slot, or None if it does not exist."""
        record = self.session.get(AvailabilityRecord, arrival_slot.starts_at)
        if record is None:
            return None
        return record_to_availability(record)

    def save(self, availability: Availability)-> None:
        """
        Update the stored record of an existing Availability, or creates it if it does not exist.
        """
        record = self.session.get(AvailabilityRecord, availability.arrival_slot.starts_at)
        new_values = availability_to_record(availability)
        if record is None:
            self.session.add(new_values)
            return
        record.capacity = new_values.capacity
        record.reserved_seats = new_values.reserved_seats