from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from datetime import datetime, date
from uuid import uuid4
import pytest
from reservations.domain.waitlist_entry import WaitlistEntry, WaitlistStatus
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.guest_count import GuestCount
from reservations.domain.contact_details import ContactDetails
from reservations.infrastructure.orm import Base
from reservations.infrastructure.sql_repositories import SqlWaitlistRepository


def my_waitlist_entry_data():
    """ A function with data of a waitlist entry. Returns the data. """
    slot = ArrivalSlot(datetime(2026, 11, 14, 21, 0))
    contact = ContactDetails(
        "Παπαδοπούλου",
        "Μαρία",
        "papadopoulou@example.com",
        "6979999999",
    )
    guest_count =GuestCount(4)
    status=WaitlistStatus.CANCELLED
    created_at=datetime(2026, 11, 10, 18, 30)
    return contact, guest_count, slot, status, created_at


def test_added_waitlist_entry_is_read_back_from_database():
    """
    Test that a waitlist added through the repository is read back by a new repository.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    waitlist_entry_id = uuid4()
    contact, guest_count, slot, status, created_at = my_waitlist_entry_data()
    waitlist_entry = WaitlistEntry(
        id=waitlist_entry_id, 
        contact=contact, 
        guest_count=guest_count, 
        arrival_slot=slot, 
        status=status, 
        created_at=created_at
    )
    
    with Session(engine) as session:
        repository = SqlWaitlistRepository(session)
        repository.add(waitlist_entry)
        session.commit()
    
    with Session(engine) as session:
        repository = SqlWaitlistRepository(session)
        loaded = repository.get(waitlist_entry.id)
        assert isinstance(loaded, WaitlistEntry)
        assert loaded.id == waitlist_entry.id
        assert loaded.contact.surname == "Παπαδοπούλου"
        assert loaded.contact.firstname == "Μαρία"
        assert loaded.contact.email == "papadopoulou@example.com"
        assert loaded.contact.phone == "6979999999"
        assert loaded.guest_count.value == 4
        assert loaded.arrival_slot.starts_at == datetime(2026, 11, 14, 21, 0)
        assert loaded.status == WaitlistStatus.CANCELLED
        assert loaded.created_at == datetime(2026, 11, 10, 18, 30)


def test_get_returns_none_for_unknown_waitlist_entry():
    """
    Test that an unknown waitlist id returns None.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        repository = SqlWaitlistRepository(session)
        loaded = repository.get(uuid4())
        assert loaded is None


def test_add_raises_for_existing_waitlist_entry():
    """
    Test that adding an existing waitlist entry raises ValueError and leaves it unchanged.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    waitlist_entry_id = uuid4()
    contact, guest_count, slot, status, created_at = my_waitlist_entry_data()
    waitlist_entry = WaitlistEntry(
        id=waitlist_entry_id, 
        contact=contact, 
        guest_count=guest_count, 
        arrival_slot=slot, 
        status=status, 
        created_at=created_at
    )
        
    with Session(engine) as session:
        repository = SqlWaitlistRepository(session)
        repository.add(waitlist_entry)
        session.commit()

    with Session(engine) as session:
        repository = SqlWaitlistRepository(session)
        with pytest.raises(ValueError):
            repository.add(waitlist_entry)
        loaded = repository.get(waitlist_entry.id)
        assert loaded.status == WaitlistStatus.CANCELLED
        assert loaded.id == waitlist_entry.id


def test_saved_waitlist_entry_is_read_back_with_new_status():
    """
    Test that promoting a waitlist entry is read back from a new repository and updates the status from Waiting to Promoted.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    waitlist_entry_id = uuid4()
    contact, guest_count, slot, status, created_at = my_waitlist_entry_data()
    waitlist_entry = WaitlistEntry(
        id=waitlist_entry_id, 
        contact=contact, 
        guest_count=guest_count, 
        arrival_slot=slot, 
        status=WaitlistStatus.WAITING, 
        created_at=created_at
    )
            
    with Session(engine) as session:
        repository = SqlWaitlistRepository(session)
        repository.add(waitlist_entry)
        session.commit()

    with Session(engine) as session:
        repository = SqlWaitlistRepository(session)
        loaded = repository.get(waitlist_entry.id)
        loaded.promote()
        repository.save(loaded)
        session.commit()

    with Session(engine) as session:
        repository = SqlWaitlistRepository(session)
        loaded = repository.get(waitlist_entry.id)
        assert loaded.status == WaitlistStatus.PROMOTED
        assert loaded.created_at == datetime(2026, 11, 10, 18, 30)


def test_save_raises_for_unknown_waitlist_entry():
    """
    Tests that saving an unknown waitlist entry raises a ValueError.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    waitlist_entry_id = uuid4()
    contact, guest_count, slot, status, created_at = my_waitlist_entry_data()
    waitlist_entry = WaitlistEntry(
        id=waitlist_entry_id, 
        contact=contact, 
        guest_count=guest_count, 
        arrival_slot=slot, 
        status=WaitlistStatus.WAITING, 
        created_at=created_at
    )
                
    with Session(engine) as session:
        repository = SqlWaitlistRepository(session)
        with pytest.raises(ValueError):
            repository.save(waitlist_entry)
        loaded = repository.get(waitlist_entry.id)
        assert loaded is None


def test_get_all_returns_entries_ordered_by_created_at():
    """
    Tests that adding 3 waitinglist entries are read back from another repository order by the datetime that are created.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    contact, guest_count, slot, status, created_at = my_waitlist_entry_data()
    waitlist_entry1 = WaitlistEntry(
        id=uuid4(), 
        contact=contact, 
        guest_count=guest_count, 
        arrival_slot=slot, 
        status=WaitlistStatus.WAITING, 
        created_at=datetime(2026, 11, 10, 18, 30)
    )
    waitlist_entry2 = WaitlistEntry(
        id=uuid4(), 
        contact=contact, 
        guest_count=guest_count, 
        arrival_slot=slot, 
        status=WaitlistStatus.WAITING, 
        created_at=datetime(2026, 11, 10, 18, 50)
    )
    waitlist_entry3 = WaitlistEntry(
        id=uuid4(), 
        contact=contact, 
        guest_count=guest_count, 
        arrival_slot=slot, 
        status=WaitlistStatus.WAITING, 
        created_at=datetime(2026, 11, 10, 18, 10)
    )

    with Session(engine) as session:
        repository = SqlWaitlistRepository(session)
        repository.add(waitlist_entry1)
        repository.add(waitlist_entry2)
        repository.add(waitlist_entry3)
        session.commit()

    with Session(engine) as session:
        repository = SqlWaitlistRepository(session)
        loaded = repository.get_all()
        for entry in loaded:
            assert isinstance(entry, WaitlistEntry)
        assert loaded[0].created_at == datetime(2026, 11, 10, 18, 10)
        assert loaded[1].created_at == datetime(2026, 11, 10, 18, 30)
        assert loaded[2].created_at == datetime(2026, 11, 10, 18, 50)


def test_get_all_returns_empty_list_when_there_are_no_entries():
    """
    Tests that when there are no saved entries in the waiting list, an empty list is returned.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
        
    with Session(engine) as session:
        repository = SqlWaitlistRepository(session)
        loaded = repository.get_all()
        assert loaded == []


def test_get_by_date_returns_only_that_day_sorted_by_created_at():
    """Return only the entries of the day, oldest first."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    contact, guest_count, slot, status, created_at = my_waitlist_entry_data()
    waitlist_entry1 = WaitlistEntry(
        id=uuid4(), 
        contact=contact, 
        guest_count=guest_count, 
        arrival_slot=slot, 
        status=WaitlistStatus.WAITING, 
        created_at=datetime(2026, 11, 10, 18, 00)
    )
    waitlist_entry2 = WaitlistEntry(
        id=uuid4(), 
        contact=contact, 
        guest_count=guest_count, 
        arrival_slot=ArrivalSlot(datetime(2026, 11, 14, 20, 0)),
        status=WaitlistStatus.WAITING, 
        created_at=datetime(2026, 11, 10, 12, 30)
    )
    waitlist_entry3 = WaitlistEntry(
        id=uuid4(), 
        contact=contact, 
        guest_count=guest_count, 
        arrival_slot=ArrivalSlot(datetime(2026, 11, 15, 00, 00)), 
        status=WaitlistStatus.WAITING, 
        created_at=datetime(2026, 11, 11, 00, 00)
    )

    with Session(engine) as session:
        repository = SqlWaitlistRepository(session)
        repository.add(waitlist_entry1)
        repository.add(waitlist_entry2)
        repository.add(waitlist_entry3)
        session.commit()

    with Session(engine) as session:
        repository = SqlWaitlistRepository(session)
        loaded = repository.get_by_date(date(2026, 11, 14))
        assert (
            [waitlist_entry.id for waitlist_entry in loaded] == [waitlist_entry2.id, waitlist_entry1.id]
        )