from datetime import datetime
from uuid import UUID
from fastapi import APIRouter, HTTPException, Depends
from typing import Annotated
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.guest_count import GuestCount
from reservations.domain.contact_details import ContactDetails
from reservations.domain.booking_policy import BookingPolicy
from reservations.api.schemas.waitlist import (
    CreateWaitlistRequest,
    WaitlistResponse,
    CancelWaitlistRequest
)
from reservations.api.dependencies import DbSession, get_booking_policy
from reservations.infrastructure.sql_repositories import (
    SqlAvailabilityRepository,
    SqlWaitlistRepository
)
from reservations.application.join_waitlist import JoinWaitlist
from reservations.application.cancel_waitlist_entry import CancelWaitlistEntry
from reservations.domain.errors import (
    OnlineBookingNotAllowedError,
    WaitlistNoLongerWaitingError
)
from reservations.application.errors import (
    SlotNotAvailableError,
    SeatsAvailableError,
    WaitlistEntryNotFoundError
)


router = APIRouter()


@router.post("/waitlist", status_code=201)
def create_waitlist_entry(
    request: CreateWaitlistRequest,
    db: DbSession,
    policy: Annotated[BookingPolicy, Depends(get_booking_policy)]
):
    """
    Add to the waitlist when there are no free seats available for the slot.
    """
    try:
        arrival_slot = ArrivalSlot(request.arrival_slot)
        guest_count = GuestCount(request.guest_count)
        contact_details = ContactDetails(
            surname=request.surname,
            firstname=request.firstname,
            email=request.email,
            phone=request.phone
        )
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    availability_repo = SqlAvailabilityRepository(db)
    waitlist_repo = SqlWaitlistRepository(db)
    use_case = JoinWaitlist(waitlist_repo, availability_repo, policy)
    try:
        created_waitlist_entry = use_case.execute(
            contact=contact_details,
            guest_count=guest_count,
            arrival_slot=arrival_slot,
            now=datetime.now()
        )
    except SeatsAvailableError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )
    except SlotNotAvailableError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
    except OnlineBookingNotAllowedError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error)
        )
    response = WaitlistResponse(
        id=str(created_waitlist_entry.id),
        surname=created_waitlist_entry.contact.surname,
        firstname=created_waitlist_entry.contact.firstname,
        guest_count=created_waitlist_entry.guest_count.value,
        arrival_slot=created_waitlist_entry.arrival_slot.starts_at,
        status=created_waitlist_entry.status.name,
        created_at=created_waitlist_entry.created_at
    )
    db.commit()
    return response


@router.post("/waitlist/{waitlist_entry_id}/cancel", status_code=200)
def cancel_waitlist_entry(
        waitlist_entry_id: UUID,
        request: CancelWaitlistRequest,
        db: DbSession
):
    """Cancel a waitlist entry when the surname matches."""
    waitlist_repo = SqlWaitlistRepository(db)
    use_case = CancelWaitlistEntry(waitlist_repo)
    try:
        cancelled_waitlist_entry = use_case.execute(
            waitlist_entry_id=waitlist_entry_id,
            surname=request.surname
        )
    except WaitlistEntryNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
    except WaitlistNoLongerWaitingError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )
    response = WaitlistResponse(
        id=str(cancelled_waitlist_entry.id),
        surname=cancelled_waitlist_entry.contact.surname,
        firstname=cancelled_waitlist_entry.contact.firstname,
        guest_count=cancelled_waitlist_entry.guest_count.value,
        arrival_slot=cancelled_waitlist_entry.arrival_slot.starts_at,
        status=cancelled_waitlist_entry.status.name,
        created_at=cancelled_waitlist_entry.created_at
    )
    db.commit()
    return response