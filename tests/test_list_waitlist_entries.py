from datetime import datetime, time, date

from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.guest_count import GuestCount
from reservations.domain.waitlist_entry import WaitlistStatus, WaitlistEntry
from reservations.application.list_waitlist_entries import ListWaitlistEntries
from reservations.domain.contact_details import ContactDetails
from reservations.infrastructure.in_memory import (InMemoryWaitlistRepository)


def request_data():
    """ A function with request and policy data."""
    contact = ContactDetails(
        "Παπαδοπούλου",
        "Μαρία",
        "papadopoulou@example.com",
        "6979999999",
    )
    guest_count = GuestCount(25)
    return contact, guest_count, 


def test_list_waitlist_entries_without_status_returns_all_of_the_day():
    """Return every status of the given day and no other day."""
    waitlist_repo = InMemoryWaitlistRepository()
    contact, guest_count = request_data()
    slot1 = ArrivalSlot(datetime(2026, 11, 14, 21, 0))
    slot2 = ArrivalSlot(datetime(2026, 11, 14, 20, 0))
    slot3 = ArrivalSlot(datetime(2026, 11, 15, 20, 0))
    waitlist_entry1 = WaitlistEntry(
        contact=contact,
        guest_count=guest_count,
        arrival_slot=slot1,
        status=WaitlistStatus.WAITING,
        created_at=datetime(2026, 11, 10, 18, 0)
    )
    waitlist_entry2 = WaitlistEntry(
        contact=contact,
        guest_count=guest_count,
        arrival_slot=slot2,
        status=WaitlistStatus.CANCELLED,
        created_at=datetime(2026, 11, 10, 12, 0)
    )
    waitlist_entry3 = WaitlistEntry(
        contact=contact,
        guest_count=guest_count,
        arrival_slot=slot3,
        status=WaitlistStatus.WAITING,
        created_at=datetime(2026, 11, 10, 15, 0)
    )
    waitlist_repo.add(waitlist_entry1)
    waitlist_repo.add(waitlist_entry2)
    waitlist_repo.add(waitlist_entry3)
    use_case = ListWaitlistEntries(waitlist_repo)
    loaded = use_case.execute(day=date(2026, 11, 14))
    id1 = waitlist_entry1.id
    id2 = waitlist_entry2.id
    assert (
        [waitlist_entry.id for waitlist_entry in loaded] == [id2, id1]
    )


def test_list_waitlist_entries_with_status_returns_only_that_status():
    """Return only the entries of the day with the given status."""
    waitlist_repo = InMemoryWaitlistRepository()
    contact, guest_count = request_data()
    slot1 = ArrivalSlot(datetime(2026, 11, 14, 21, 0))
    slot2 = ArrivalSlot(datetime(2026, 11, 14, 20, 0))
    slot3 = ArrivalSlot(datetime(2026, 11, 15, 20, 0))
    waitlist_entry1 = WaitlistEntry(
        contact=contact,
        guest_count=guest_count,
        arrival_slot=slot1,
        status=WaitlistStatus.WAITING,
        created_at=datetime(2026, 11, 10, 18, 0)
    )
    waitlist_entry2 = WaitlistEntry(
        contact=contact,
        guest_count=guest_count,
        arrival_slot=slot2,
        status=WaitlistStatus.CANCELLED,
        created_at=datetime(2026, 11, 10, 12, 0)
    )
    waitlist_entry3 = WaitlistEntry(
        contact=contact,
        guest_count=guest_count,
        arrival_slot=slot3,
        status=WaitlistStatus.CANCELLED,
        created_at=datetime(2026, 11, 10, 15, 0)
    )
    waitlist_repo.add(waitlist_entry1)
    waitlist_repo.add(waitlist_entry2)
    waitlist_repo.add(waitlist_entry3)
    use_case = ListWaitlistEntries(waitlist_repo)
    loaded = use_case.execute(
        day=date(2026, 11, 14),
        status=WaitlistStatus.CANCELLED
    )
    assert (
        [waitlist_entry.id for waitlist_entry in loaded] == [waitlist_entry2.id]
    )