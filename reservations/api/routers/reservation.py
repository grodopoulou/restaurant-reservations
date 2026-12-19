from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends
from typing import Annotated
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.guest_count import GuestCount
from reservations.domain.contact_details import ContactDetails
from reservations.domain.booking_policy import BookingPolicy
from reservations.api.schemas.reservation import (
    CreateReservationRequest,
    ReservationResponse
)
from reservations.api.dependencies import DbSession, get_booking_policy
from reservations.infrastructure.sql_repositories import (
    SqlAvailabilityRepository,
    SqlReservationRepository
)
from reservations.application.create_reservation import CreateReservation
from reservations.domain.errors import (
    OnlineBookingNotAllowedError,
    NotEnoughSeatsError
)
from reservations.application.errors import SlotNotAvailableError


router = APIRouter()


@router.post("/reservations", status_code=201)
def create_reservation(
    request: CreateReservationRequest,
    db: DbSession,
    policy: Annotated[BookingPolicy, Depends(get_booking_policy)]
):
    """Translate a create reservation request into domain objects."""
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
    reservation_repo = SqlReservationRepository(db)
    use_case = CreateReservation(availability_repo, reservation_repo, policy)
    try:
        created_reservation = use_case.execute(
            contact=contact_details,
            guest_count=guest_count,
            arrival_slot=arrival_slot,
            now=datetime.now()
        )
    except OnlineBookingNotAllowedError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error)
        )
    except SlotNotAvailableError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
    except NotEnoughSeatsError:
        raise HTTPException(
            status_code=409,
            detail=(
                "Δεν υπάρχει διαθεσιμότητα για την ώρα που επιλέξατε. "
                "Μπορείτε να μπείτε σε λίστα αναμονής εάν το επιθυμείτε."
            )
        )
    response = ReservationResponse(
        id=str(created_reservation.id),
        surname=created_reservation.contact.surname,
        firstname=created_reservation.contact.firstname,
        guest_count=created_reservation.guest_count.value,
        arrival_slot=created_reservation.arrival_slot.starts_at,
        status=created_reservation.status.name
    )
    db.commit()
    return response