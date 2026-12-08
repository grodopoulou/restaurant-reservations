from datetime import datetime
from pydantic import BaseModel


class AvailabilityResponse(BaseModel):
    """
    A class to represent the availability data returned by the API.
    """
    arrival_slot: datetime
    free_seats: int