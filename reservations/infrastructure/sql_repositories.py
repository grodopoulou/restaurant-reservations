from sqlalchemy.orm import Session
from uuid import UUID
from reservations.domain.reservation import Reservation
from reservations.infrastructure.orm import ReservationRecord
from reservations.infrastructure.mappers import reservation_to_record, record_to_reservation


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