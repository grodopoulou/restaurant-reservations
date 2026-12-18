from fastapi import APIRouter, HTTPException
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.guest_count import GuestCount
from reservations.domain.contact_details import ContactDetails
from reservations.api.schemas.reservation import CreateReservationRequest


router = APIRouter()


@router.post("/reservations")
def create_reservation(request: CreateReservationRequest):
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