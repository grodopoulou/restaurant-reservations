from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from datetime import datetime
from uuid import uuid4
from reservations.infrastructure.orm import Base, ReservationRecord, AvailabilityRecord, WaitlistEntryRecord


def test_reservation_record_is_saved_and_read_back():
    """
    Test that a ReservationRecord saved in one session can be read back unchanged in a new session.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    reservation_id=uuid4()
    reservation = ReservationRecord(
        id=reservation_id, 
        surname="Παπαδοπούλου", 
        firstname="Μαρία", 
        email="papadopoulou@gmail.com", 
        phone="6979999999", 
        guest_count= 4, 
        arrival_slot= datetime(2026, 11, 14, 21, 0), 
        status="CONFIRMED"
        )

    with Session(engine) as session:
        session.add(reservation)
        session.commit()

    with Session(engine) as session:
        loaded = session.get(ReservationRecord, reservation_id)
        assert loaded.id == reservation_id
        assert loaded.surname == "Παπαδοπούλου"
        assert loaded.firstname == "Μαρία"
        assert loaded.email == "papadopoulou@gmail.com"
        assert loaded.phone == "6979999999"
        assert loaded.guest_count == 4
        assert loaded.arrival_slot == datetime(2026, 11, 14, 21, 0)
        assert loaded.status == "CONFIRMED"


def test_availability_record_is_saved_and_read_back():
    """
    Test that an AvailabilityRecord saved in one session can be read back unchanged in a new session.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    slot = datetime(2026, 11, 14, 21, 0)

    availability_record = AvailabilityRecord(arrival_slot=slot, capacity=20, reserved_seats=6)

    with Session(engine) as session:
        session.add(availability_record)
        session.commit()

    with Session(engine) as session:
        loaded = session.get(AvailabilityRecord, slot)
        assert loaded.arrival_slot == slot
        assert loaded.capacity == 20
        assert loaded.reserved_seats == 6


def test_waitlist_entry_record_is_saved_and_read_back():
    """
    Test that a WaitlistEntryRecord saved in one session can be read back unchanged in a new session.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    entry_id=uuid4()
    entry_record = WaitlistEntryRecord(
        id=entry_id,
        surname="Παπαδοπούλου",
        firstname="Μαρία",
        email="papadopoulou@example.com",
        phone="6979999999",
        guest_count=4,
        arrival_slot=datetime(2026, 11, 14, 21, 0),
        status="CANCELLED",
        created_at=datetime(2026, 11, 10, 18, 30)
    )

    with Session(engine) as session:
        session.add(entry_record)
        session.commit()

    with Session(engine) as session:
        loaded = session.get(WaitlistEntryRecord, entry_id)
        assert loaded.id == entry_id
        assert loaded.surname == "Παπαδοπούλου"
        assert loaded.firstname == "Μαρία"
        assert loaded.email == "papadopoulou@example.com"
        assert loaded.phone == "6979999999"
        assert loaded.guest_count == 4
        assert loaded.arrival_slot == datetime(2026, 11, 14, 21, 0)
        assert loaded.status == "CANCELLED"
        assert loaded.created_at == datetime(2026, 11, 10, 18, 30)