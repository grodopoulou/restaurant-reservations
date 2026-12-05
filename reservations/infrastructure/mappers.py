from datetime import datetime
from uuid import uuid4
from reservations.domain.reservation import Reservation, ReservationStatus
from reservations.domain.contact_details import ContactDetails
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.guest_count import GuestCount
from reservations.domain.availability import Availability
from reservations.domain.waitlist_entry import WaitlistEntry, WaitlistStatus
from reservations.infrastructure.orm import ReservationRecord, AvailabilityRecord,WaitlistEntryRecord


def reservation_to_record(reservation: Reservation) -> ReservationRecord:
    """
    A function that converts a Reservation into a ReservationRecord and returns the ReservationRecord.
    """
    return ReservationRecord(
        id=reservation.id,
        surname=reservation.contact.surname,
        firstname=reservation.contact.firstname,
        email=reservation.contact.email,
        phone=reservation.contact.phone,
        guest_count=reservation.guest_count.value,
        arrival_slot=reservation.arrival_slot.starts_at,
        status=reservation.status.name
    )


def record_to_reservation(record: ReservationRecord) -> Reservation:
    """
    A function that converts a ReservationRecord into a Reservation and returns the Reservation.
    """
    
    contact = ContactDetails(
        record.surname,
        record.firstname,
        record.email,
        record.phone
    )
    return Reservation(
        contact,
        guest_count=GuestCount(record.guest_count),
        arrival_slot=ArrivalSlot(record.arrival_slot),
        id=record.id,
        status=ReservationStatus[record.status]
    )


def availability_to_record(availability: Availability) -> AvailabilityRecord:
    """
    A function that converts an Availability into an AvailabilityRecord and returns the AvailabilityRecord.
    """
    return AvailabilityRecord(
        arrival_slot=availability.arrival_slot.starts_at,
        capacity=availability.capacity,
        reserved_seats=availability.reserved_seats
    )


def record_to_availability(record: AvailabilityRecord) -> Availability:
    """
    A function that converts an AvailabilityRecord into an Availability and returns the Availability.
    """
    return Availability(
        arrival_slot=ArrivalSlot(record.arrival_slot),
        capacity=record.capacity,
        reserved_seats=record.reserved_seats
        )


def waitlist_entry_to_record(waitlist_entry: WaitlistEntry) -> WaitlistEntryRecord:
    """
    A function that converts a WaitlistEntry into a WaitlistEntryRecord and returns the WaitlistEntryRecord.
    """
    return WaitlistEntryRecord(
        id=waitlist_entry.id,
        surname=waitlist_entry.contact.surname,
        firstname=waitlist_entry.contact.firstname,
        email=waitlist_entry.contact.email,
        phone=waitlist_entry.contact.phone,
        guest_count=waitlist_entry.guest_count.value,
        arrival_slot=waitlist_entry.arrival_slot.starts_at,
        status=waitlist_entry.status.name,
        created_at=waitlist_entry.created_at
    )


def record_to_waitlist_entry(record: WaitlistEntryRecord) -> WaitlistEntry:
    """
    A function that converts a WaitlistEntryRecord into a WaitlistEntry and returns the WaitlistEntry.
    """
    contact = ContactDetails(
        record.surname,
        record.firstname,
        record.email,
        record.phone
    )
    return WaitlistEntry(
        contact,
        guest_count=GuestCount(record.guest_count),
        arrival_slot=ArrivalSlot(record.arrival_slot),
        id=record.id,
        status=WaitlistStatus[record.status],
        created_at=record.created_at
    )