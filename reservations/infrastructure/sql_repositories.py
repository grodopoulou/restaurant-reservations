from sqlalchemy.orm import Session
from sqlalchemy import select
from uuid import UUID
from datetime import date, datetime, time, timedelta
from reservations.domain.reservation import Reservation
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.availability import Availability
from reservations.domain.waitlist_entry import WaitlistEntry
from reservations.domain.repositories import ReservationRepository, AvailabilityRepository, WaitlistRepository
from reservations.infrastructure.orm import ReservationRecord, AvailabilityRecord, WaitlistEntryRecord
from reservations.infrastructure.mappers import reservation_to_record, record_to_reservation, availability_to_record, record_to_availability, waitlist_entry_to_record, record_to_waitlist_entry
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


class SqlWaitlistRepository(WaitlistRepository):
    """Saves waitlist entry in an SQL database through a SQLAlchemy session."""

    def __init__(self, session: Session):
        """
        Initializes the repository.

        Parameters:
            session (Session): the session used to read and write records.
        """
        self.session = session

    def add(self, waitlist_entry: WaitlistEntry) -> None:
        """Convert a WaitlistEntry to a record and add it to the session."""
        record = waitlist_entry_to_record(waitlist_entry)
        existing = self.session.get(WaitlistEntryRecord, waitlist_entry.id)
        if existing is not None:
            raise ValueError("Η αναμονή υπάρχει ήδη.")
        self.session.add(record)

    def get(self, waitlist_entry_id: UUID) -> WaitlistEntry | None:
        """Return the WaitlistEntry with the given id, or None if it does not exist."""
        record = self.session.get(WaitlistEntryRecord, waitlist_entry_id)
        if record is None:
            return None
        return record_to_waitlist_entry(record)

    def save(self, waitlist_entry: WaitlistEntry) -> None:
        """Update the stored record of an existing WaitlistEntry. The datetime that the waitlist entry is created can not update."""
        record = self.session.get(WaitlistEntryRecord, waitlist_entry.id)
        if record is None:
            raise ValueError("Η αναμονή δεν υπάρχει ήδη.")
        new_values = waitlist_entry_to_record(waitlist_entry)
        record.surname = new_values.surname
        record.firstname = new_values.firstname
        record.email = new_values.email
        record.phone = new_values.phone
        record.arrival_slot = new_values.arrival_slot
        record.guest_count = new_values.guest_count
        record.status = new_values.status


    def get_all(self) -> list[WaitlistEntry]:
        """
        Returns all waitlist entries, ordered from oldest to newest.
        """
        stmt = select(WaitlistEntryRecord).order_by(WaitlistEntryRecord.created_at)
        records = self.session.scalars(stmt).all()
        return list(map(lambda item: record_to_waitlist_entry(item), records))


    def get_by_date(self, day: date) -> list[WaitlistEntry]:
        """
        Returns a list of WaitlistEntries of the day, or an empty list, sorted by created time.
        """
        start = datetime.combine(day, time.min)
        end = start + timedelta(days=1)
        stmt = (
            select(WaitlistEntryRecord)
            .where(WaitlistEntryRecord.arrival_slot >= start, WaitlistEntryRecord.arrival_slot < end)
            .order_by(WaitlistEntryRecord.created_at)
        )
        records = self.session.scalars(stmt).all()
        return list(map(lambda item: record_to_waitlist_entry(item), records))