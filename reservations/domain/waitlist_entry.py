from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.contact_details import ContactDetails
from reservations.domain.guest_count import GuestCount
from reservations.domain.errors import WaitlistNoLongerWaitingError

from enum import Enum
from uuid import uuid4, UUID
from datetime import datetime


class WaitlistStatus(Enum):
    """
    A class to represent the status of the waiting list.
    ENUM because we have three values for the status of the waiting list.
        WAITING,
        PROMOTED,
        CANCELLED
    """
    WAITING = "Waiting"
    PROMOTED = "Promoted"
    CANCELLED = "Cancelled"


class WaitlistEntry:
    """
    Entity with a unique id.
    """
    def __init__(self,
                 contact: ContactDetails,
                 guest_count: GuestCount,
                 arrival_slot: ArrivalSlot,
                 id: UUID | None = None,
                 status: WaitlistStatus | None = None,
                 created_at: datetime | None = None
                 ):
        """
        Initializes the details of the waiting list.
        
        Parameters are the same with the reservation:
            contact (ContactDetails): contact details of the reservation
            guest_count (GuestCount): the number of guest for the reservation
            arrival_slot (ArrivalSlot): the arrival datetime
            id (UUID | None): an existing unique id, if missing, a new one is generated
            status (WaitlistStatus | None): status of the waitlist entry, if missing, WAITING is used
            created_at (datetime | None): the time the entry joined the waitlist, if missing, the current time is used
        """
        if id is None:
            self.id = uuid4()
        else:
            self.id = id
        if status is None:
            self.status = WaitlistStatus.WAITING
        else:
            self.status = status
        if created_at is None:
            self.created_at = datetime.now()
        else:
            self.created_at = created_at
        self.contact = contact
        self.guest_count = guest_count
        self.arrival_slot = arrival_slot

    def cancel(self):
        """
        Cancel a reservation of the waiting list if the status is waiting.
    
        Raises:
            WaitlistNoLongerWaitingError: If the waiting status is not waiting.
        """
        if self.status != WaitlistStatus.WAITING:
            raise WaitlistNoLongerWaitingError("Η αίτηση αναμονής που ζητήσατε δεν μπορεί να ακυρωθεί.")
        self.status = WaitlistStatus.CANCELLED

    def promote(self):
        """
        Promote a reservation of the waiting list if the status is waiting.
        
        Raises:
            ValueError: If the waiting status is not waiting.
        """
        if self.status != WaitlistStatus.WAITING:
            raise ValueError("Η αίτηση αναμονής που ζητήσατε δεν μπορεί να γίνει κράτηση.")
        self.status = WaitlistStatus.PROMOTED