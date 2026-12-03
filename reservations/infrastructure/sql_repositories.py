from sqlalchemy.orm import Session
from uuid import UUID
from reservations.domain.reservation import Reservation
from reservations.infrastructure.orm import ReservationRecord
from reservations.infrastructure.mappers import reservation_to_record, record_to_reservation
from reservations.domain.errors import UnknownReservationError


class SqlReservationRepository:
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