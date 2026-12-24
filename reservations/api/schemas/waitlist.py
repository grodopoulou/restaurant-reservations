from datetime import datetime
from pydantic import BaseModel

from reservations.domain.waitlist_entry import WaitlistStatus


class CreateWaitlistRequest(BaseModel):
    """A class to represent the data needed to create a waitlist entry."""
    surname: str
    firstname: str
    email: str
    phone: str
    guest_count: int
    arrival_slot: datetime


class CancelWaitlistRequest(BaseModel):
    """A class to represent the data needed to cancel a waitlist entry."""
    surname: str


class WaitlistResponse(BaseModel):
    """A class to represent the waitlist data returned by the API."""
    id: str
    surname: str
    firstname: str
    guest_count: int
    arrival_slot: datetime
    status: str
    created_at: datetime


class WaitlistEntryAdminResponse(BaseModel):
    """A class to represent a waitlist entry as returned to the admin."""
    id: str
    surname: str
    firstname: str
    phone: str
    email: str
    guest_count: int
    status: WaitlistStatus
    created_at: datetime
    arrival_slot: datetime
    