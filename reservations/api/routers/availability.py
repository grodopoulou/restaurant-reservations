from datetime import datetime
from typing import Annotated
from fastapi import APIRouter, HTTPException, Query
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.infrastructure.sql_repositories import SqlAvailabilityRepository
from reservations.api.schemas.availability import AvailabilityResponse
from reservations.api.dependencies import DbSession


router = APIRouter()


@router.get("/availability")
def get_availability(
    slot: Annotated[
        datetime,
        Query(
            description="Datetime without milliseconds, 2026-12-20T21:00", examples=["2026-12-20T21:00"]
        )
    ],
    db: DbSession
) -> AvailabilityResponse:
    """Return the free seats for the given arrival hour."""
    try:
        arrival_slot = ArrivalSlot(slot)
    except ValueError:
        raise HTTPException(
            status_code=422,
            detail="Invalid datetime."
        )
    availability = SqlAvailabilityRepository(db).get(arrival_slot)
    if availability is None:
        raise HTTPException(
            status_code=404,
            detail="No availability found for this time."
        )
    return AvailabilityResponse(arrival_slot=slot, free_seats=availability.free_seats)