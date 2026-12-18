from datetime import time
from typing import Annotated
from fastapi import Depends
from sqlalchemy.orm import Session
from reservations.domain.booking_policy import BookingPolicy
from reservations.infrastructure.database.session import get_session


DbSession = Annotated[Session, Depends(get_session)]


def get_booking_policy() -> BookingPolicy:
    """Return the policy that applies to online reservations."""
    return BookingPolicy(
        last_online_arrival_time=time(23, 0),
        same_day_cutoff_time=time(20, 0),
        max_guest_count=100,
        restaurant_phone="2102000000",
    )