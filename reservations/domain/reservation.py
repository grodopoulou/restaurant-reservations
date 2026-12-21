from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.guest_count import GuestCount
from reservations.domain.contact_details import ContactDetails
from reservations.domain.errors import DoubleCancelReservationError

from uuid import uuid4, UUID
from enum import Enum


class ReservationStatus(Enum):
    """
        A class to represent the status of a reservation.
        ENUM because we have two values for the reservation status.
        CANCELLED,
        CONFIRMED
    """
    CANCELLED = "Cancelled"
    CONFIRMED = "Confirmed"


class Reservation:
    """
        Entity with a unique id.
    """
    def __init__(
            self,
            contact: ContactDetails,
            guest_count: GuestCount,
            arrival_slot: ArrivalSlot,
            id: UUID | None = None,
            status: ReservationStatus | None = None):
        """
        Initializes the reservation.

        Parameters:
            contact (ContactDetails): contact details of the reservation
            guest_count (GuestCount): the number of guest for the reservation
            arrival_slot (ArrivalSlot): the arrival datetime
            id (UUID | None): an existing id; if missing, a new one is generated
            status (ReservationStatus | None): an existing status; if missing, CONFIRMED is used
        """
        if id is None:
            self.id = uuid4()
        else:
            self.id = id
        if status is None:
            self.status = ReservationStatus.CONFIRMED
        else:
            self.status = status
        self.contact = contact
        self.guest_count = guest_count
        self.arrival_slot = arrival_slot
        

    def cancel(self):
        """
        Cancel a reservation if that is confirmed.

        Raises:
            DoubleCancelReservationError: If the reservation is already cancelled.
        """
        if self.status == ReservationStatus.CANCELLED:
            raise DoubleCancelReservationError(
                "Η κράτηση που ζητήσατε είναι ήδη ακυρωμένη."
            )
        self.status = ReservationStatus.CANCELLED
