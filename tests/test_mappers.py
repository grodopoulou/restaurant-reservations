from datetime import datetime
from uuid import uuid4
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.guest_count import GuestCount
from reservations.domain.contact_details import ContactDetails
from reservations.domain.reservation import Reservation, ReservationStatus
from reservations.domain.availability import Availability
from reservations.domain.waitlist_entry import WaitlistEntry,WaitlistStatus
from reservations.infrastructure.mappers import reservation_to_record, record_to_reservation, availability_to_record, record_to_availability, waitlist_entry_to_record,record_to_waitlist_entry
from reservations.infrastructure.orm import ReservationRecord, AvailabilityRecord, WaitlistEntryRecord


def test_reservation_is_mapped_to_record():
    """
    Test that a reservation is converted successfully into ReservationRecord.
    """
    contact = ContactDetails("Παπαδοπούλου", "Μαρία", "papadopoulou@example.com", "6979999999")
    guest_count = GuestCount(4)
    slot = ArrivalSlot(datetime(2026, 11, 14, 21, 0))
    reservation = Reservation(contact, guest_count, slot)
    record = reservation_to_record(reservation)
    assert isinstance(record, ReservationRecord)
    assert record.id == reservation.id
    assert record.surname == "Παπαδοπούλου"
    assert record.firstname == "Μαρία"
    assert record.email == "papadopoulou@example.com"
    assert record.phone == "6979999999"
    assert record.guest_count == 4
    assert record.arrival_slot == datetime(2026, 11, 14, 21, 0)
    assert record.status == "CONFIRMED"


def test_record_is_mapped_to_reservation():
    """
    Test that a ReservationRecord is converted successfully into Reservation.
    """
    record_id = uuid4()
    record = ReservationRecord(
        id=record_id,
        surname="Παπαδοπούλου",
        firstname="Μαρία",
        email="papadopoulou@example.com",
        phone="6979999999",
        guest_count= 4,
        arrival_slot= datetime(2026, 11, 14, 21, 0),
        status="CANCELLED"
        )
    reservation = record_to_reservation(record)
    assert isinstance(reservation, Reservation)
    assert reservation.id == record_id
    assert reservation.status == ReservationStatus.CANCELLED
    assert reservation.contact.surname == "Παπαδοπούλου"
    assert reservation.contact.firstname == "Μαρία"
    assert reservation.contact.email == "papadopoulou@example.com"
    assert reservation.contact.phone == "6979999999"
    assert reservation.guest_count.value == 4
    assert reservation.arrival_slot.starts_at == datetime(2026, 11, 14, 21, 0)


def test_availability_is_mapped_to_record():
    """
    Test that an Availability is converted successfully into AvailabilityRecord.
    """
    slot = ArrivalSlot(datetime(2026, 11, 14, 21, 0))
    availability = Availability(
        arrival_slot=slot, 
        capacity=20, 
        reserved_seats=6
        )
    record = availability_to_record(availability)
    assert isinstance(record, AvailabilityRecord)
    assert record.arrival_slot == datetime(2026, 11, 14, 21, 0)
    assert record.capacity == 20
    assert record.reserved_seats == 6


def test_record_is_mapped_to_availability():
    """
    Test that an AvailabilityRecord is converted successfully into Availability.
    """
    slot = datetime(2026, 11, 14, 21, 0)
    record = AvailabilityRecord(
        arrival_slot=slot,
        capacity=20, 
        reserved_seats=6
    )
    availability = record_to_availability(record)
    assert isinstance(availability, Availability)
    assert availability.arrival_slot.starts_at == (datetime(2026, 11, 14, 21, 0))
    assert availability.capacity == 20
    assert availability.reserved_seats == 6
    assert availability.free_seats == 14


def test_waitlist_entry_is_mapped_to_record():
    """
    Test that a waitlist_entry is converted successfully into WaitlistEntryRecord.
    """
    entry_id=uuid4()
    contact = ContactDetails("Παπαδοπούλου", "Μαρία", "papadopoulou@example.com", "6979999999")
    guest_count = GuestCount(4)
    slot = ArrivalSlot(datetime(2026, 11, 14, 21, 0))
    waitlist_entry = WaitlistEntry(
        id=entry_id,
        contact=contact,
        guest_count=guest_count,
        arrival_slot=slot,
        status=WaitlistStatus.CANCELLED,
        created_at=datetime(2026, 11, 10, 18, 30)
    )
    record = waitlist_entry_to_record(waitlist_entry)
    assert isinstance(record, WaitlistEntryRecord)
    assert record.id == entry_id
    assert record.surname == "Παπαδοπούλου"
    assert record.firstname == "Μαρία"
    assert record.email == "papadopoulou@example.com"
    assert record.phone == "6979999999"
    assert record.guest_count == 4
    assert record.arrival_slot == datetime(2026, 11, 14, 21, 0)
    assert record.status == "CANCELLED"
    assert record.created_at == datetime(2026, 11, 10, 18, 30)


def test_record_is_mapped_to_waitlist_entry():
    """
    Test that a WaitlistEntryRecord is converted successfully into WaitlistEntry.
    """
    record_id = uuid4()
    record = WaitlistEntryRecord(
        id=record_id,
        surname="Παπαδοπούλου",
        firstname="Μαρία",
        email="papadopoulou@example.com",
        phone="6979999999",
        guest_count=4,
        arrival_slot=datetime(2026, 11, 14, 21, 0),
        status="WAITING",
        created_at=datetime(2026, 11, 10, 18, 30)
    )
    waitlist_entry = record_to_waitlist_entry(record)
    assert isinstance(waitlist_entry, WaitlistEntry)
    assert waitlist_entry.id == record_id
    assert waitlist_entry.status == WaitlistStatus.WAITING
    assert waitlist_entry.contact.surname == "Παπαδοπούλου"
    assert waitlist_entry.contact.firstname == "Μαρία"
    assert waitlist_entry.contact.email == "papadopoulou@example.com"
    assert waitlist_entry.contact.phone == "6979999999"
    assert waitlist_entry.guest_count.value == 4
    assert waitlist_entry.arrival_slot.starts_at == datetime(2026, 11, 14, 21, 0)
    assert waitlist_entry.created_at == datetime(2026, 11, 10, 18, 30)