from datetime import datetime
from pydantic import BaseModel


class CreateReservationRequest(BaseModel):
    """
    A class to represent the data needed to create a reservation.
    """
    surname: str
    firstname: str
    email: str
    phone: str
    guest_count: int
    arrival_slot: datetime


class ReservationResponse(BaseModel):
    """
    A class to represent the reservation data returned by the API.
    """
    id: str
    surname: str
    firstname: str
    guest_count: int
    arrival_slot: datetime
    status: str