import pytest
from datetime import datetime
from uuid import uuid4
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.guest_count import GuestCount
from reservations.domain.contact_details import ContactDetails
from reservations.domain.waitlist_entry import WaitlistStatus, WaitlistEntry
from reservations.domain.errors import WaitlistNoLongerWaitingError


def my_waitlist_entry():
    """Make a wait list entry."""
    return WaitlistEntry(ContactDetails("Παπαδοπούλου", "Μαρία", "papadopoulou@example.com", "6979999999"), GuestCount(4), ArrivalSlot(datetime(2026, 11, 14, 21, 0)))


def test_new_waitlist_entry_is_waiting():
    """
    Test a new wait list entry if the status is Waiting.
    """
    waitlist_entry = my_waitlist_entry()
    assert waitlist_entry.status == WaitlistStatus.WAITING


def test_cancel_waitlist_entry():
    """
    Test if we cancel a wait list entry the Waitlist Status should be Cancelled.
    """
    waitlist_entry = my_waitlist_entry()
    waitlist_entry.cancel()
    assert waitlist_entry.status == WaitlistStatus.CANCELLED


def test_promote_waitlist_entry():
    """
    Test if we promote a wait list entry the Waitlist Status should be Promoted.
    """
    waitlist_entry = my_waitlist_entry()
    waitlist_entry.promote()
    assert waitlist_entry.status == WaitlistStatus.PROMOTED


def test_rejects_cancel_an_already_cancelled_waitlist_entry():
    """
    Test a cancelled wait list entry can not be cancelled.
    Raises WaitlistNoLongerWaitingError. The status of the waitlist entry should be Cancelled.
    """
    waitlist_entry = my_waitlist_entry()
    waitlist_entry.cancel()
    with pytest.raises(WaitlistNoLongerWaitingError):
        waitlist_entry.cancel()
    assert waitlist_entry.status == WaitlistStatus.CANCELLED


def test_rejects_cancel_a_promoted_waitlist_entity():
    """
    Test a promoted wait list entry should not be cancelled.
    Raises WaitlistNoLongerWaitingError. The status of the waitlist entry should be Promoted.
    """
    waitlist_entry = my_waitlist_entry()
    waitlist_entry.promote()
    with pytest.raises(WaitlistNoLongerWaitingError):
        waitlist_entry.cancel()
    assert waitlist_entry.status == WaitlistStatus.PROMOTED


def test_rejects_promoting_a_cancelled_waitlist_entry():
    """
    Test that a cancelled wait list entry should not be promoted.
    Raises ValueError. The status of the waitlist entry should be cancelled.
    """
    waitlist_entry = my_waitlist_entry()
    waitlist_entry.cancel()
    with pytest.raises(ValueError):
        waitlist_entry.promote()
    assert waitlist_entry.status == WaitlistStatus.CANCELLED


def test_id_must_be_unique():
    """
    Test if two wait list entities with same details have two different ids.
    """
    waitlist_entry1 = my_waitlist_entry()
    waitlist_entry2 = my_waitlist_entry()
    assert waitlist_entry1.id != waitlist_entry2.id


def test_waitlist_entry_keeps_given_id_status_and_created_at():
    """
    Test that a record created with provided id, status, and created_at values ​​retains them as they are.
    """
    entry_id = uuid4()
    entry_status = WaitlistStatus.CANCELLED
    entry_created_at = datetime(2026, 11, 10, 18, 30)
    entry_contact = ContactDetails("Παπαδοπούλου", "Μαρία", "papadopoulou@example.com", "6979999999")
    entry_guest_count = GuestCount(4)
    entry_slot = ArrivalSlot(datetime(2026, 11, 14, 21, 0))
    waitlist_entry = WaitlistEntry(
        contact=entry_contact,
        guest_count=entry_guest_count,
        arrival_slot=entry_slot,
        id=entry_id,
        status=entry_status,
        created_at=entry_created_at
        )
    assert waitlist_entry.id == entry_id
    assert waitlist_entry.created_at == datetime(2026, 11, 10, 18, 30)
    assert waitlist_entry.status == WaitlistStatus.CANCELLED


def test_new_waitlist_entry_gets_a_created_at():
    """
    Test that a new waitlist entry takes time to create and has a status of WAITING.
    """
    waitlist_entry = my_waitlist_entry()
    assert isinstance(waitlist_entry.created_at, datetime)
    assert waitlist_entry.status == WaitlistStatus.WAITING