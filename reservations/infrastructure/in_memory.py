from uuid import UUID
from datetime import date

from reservations.domain.repositories import AvailabilityRepository, ReservationRepository, WaitlistRepository
from reservations.domain.availability import Availability
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.reservation import Reservation
from reservations.domain.waitlist_entry import WaitlistEntry
from reservations.domain.errors import UnknownReservationError


class InMemoryAvailabilityRepository(AvailabilityRepository):
    """
    Keeps the Availability in memory and is used for tests.

    Functions:
        Save
        Get
    """
    def __init__(self):
        """
        It creates an empty dictionary. The field is internal and cannot be accessed from outside.
        """
        self._items = {}

    def save(self, availability: Availability):
        """
        Saves the Availability (new or updated).

        Args:
            availability (Availability): the availability, capacity and reserved seats, of one arrival slot. Updates if availability exists

        Returns: 
        Nothing
        """
        self._items[availability.arrival_slot] = availability

    def get(self, arrival_slot: ArrivalSlot) -> Availability | None:
        """
        Gets the availability for a specific time.
        
        Args:
            arrival_slot (ArrivalSlot): the time for the arrival.

        Returns:
        The availability for the time, or None if it does not exist.
        """
        return self._items.get(arrival_slot)



class InMemoryReservationRepository(ReservationRepository):
    """
    Keeps the Reservation in memory and is used for tests.

    Functions:
        Add
        Get
    """
    def __init__(self):
        """
        It creates an empty dictionary. The field is internal and cannot be accessed from outside.
        """
        self._items = {}

    def add(self, reservation: Reservation):
        """
        Stores the Reservation.
        
        Args:
            reservation (Reservation): the contact details, number of guests and arrival_slot information of the reservation.
        
        Returns: 
        Nothing
        """
        self._items[reservation.id] = reservation

    def get(self, reservation_id: UUID) -> Reservation | None:
        """
        Gets the reservation of a unique id.

        Args:
            reservation_id (UUID): unique id for a specific reservation.
        
        Returns:
        The reservation for this unique id, or None if it does not exist.
        """
        return self._items.get(reservation_id)

    def save(self, reservation: Reservation):
        """
        Saves the updated Reservation.
            
        Args:
            reservation (Reservation): the changes of contact details, number of guests and arrival_slot information of the Reservation.
            
        Returns: 
        Nothing
        """
        if reservation.id not in self._items:
            raise UnknownReservationError("Η κράτηση δεν υπάρχει.")
        self._items[reservation.id] = reservation


class InMemoryWaitlistRepository(WaitlistRepository):
    """
    Keeps the Waitlist in memory and is used for tests.

    Functions:
        Add
        Get
        Get_all
        Save
    """
    def __init__(self):
        """
        It creates an empty dictionary. The field is internal and cannot be accessed from outside.
        """
        self._items = {}

    def add(self, waitlist_entry: WaitlistEntry):
        """
        Stores the WaitlistEntry.
        
        Args:
            waitlist_entry (WaitlistEntry): the contact details, number of guests and arrival_slot information of the waitlist entry.
        
        Returns: 
        Nothing
        """
        if waitlist_entry.id in self._items:
             raise ValueError("Η αναμονή υπάρχει ήδη.")
        self._items[waitlist_entry.id] = waitlist_entry

    def get(self, waitlist_entry_id: UUID) -> WaitlistEntry | None:
        """
        Gets the Waitlist Entry of a unique id.

        Args:
            waitlist_entry_id (UUID): unique id for a specific waitlist entry.
        
        Returns:
        The waitlist entry_id for this unique id, or None if it does not exist.
        """
        return self._items.get(waitlist_entry_id)

    def get_all(self) -> list[WaitlistEntry]:
        """
        When this function called returns all the waitlist entries, or an empty list if none exists.
        """
        return list(self._items.values())

    def save(self, waitlist_entry: WaitlistEntry):
        """
        Saves the updated WaitlistEntry.
            
        Args:
            waitlist_entry (WaitlistEntry): the changes of contact details, number of guests and arrival_slot information of the waitlist entry.
            
        Returns: 
        Nothing
        """
        if waitlist_entry.id not in self._items:
            raise ValueError("Η αναμονή δεν υπάρχει ήδη.")
        self._items[waitlist_entry.id] = waitlist_entry

    def get_by_date(self, day: date) -> list[WaitlistEntry]:
        """
        Returns a list of WaitlistEntries of the day, or an empty list, sorted by created time.
        """
        matching = []
        for waitlist in self.get_all():
            if waitlist.arrival_slot.starts_at.date() == day:
                matching.append(waitlist)
        matching.sort(key=lambda waitlist: waitlist.created_at)
        return matching