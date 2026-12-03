from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.guest_count import GuestCount
from reservations.domain.errors import NotEnoughSeatsError


class Availability:
    """
    A class to represent the availability.
    """
    def __init__(self, arrival_slot: ArrivalSlot, capacity: int, reserved_seats: int = 0):
        """
        Initializes the Availability with arrival_slot, capacity and reserved seats. If the reserved seats are not given then will be zero.
        
        Parameters:
        arrival_slot(ArrivalSlot): arrival slot of the reservation
        capacity(int): seating capacity
        reserved_seats(int): the reserved seats of this availability
        """

        if capacity < 0:
            raise ValueError("Η χωρητικότητα δεν μπορεί να είναι αρνητικός αριθμός.")
        if reserved_seats < 0:
            raise ValueError("Οι δεσμευμένες θέσεις δεν μπορεί να είναι αρνητικός αριθμός.")
        if reserved_seats > capacity:
            raise ValueError("Οι δεσμευμένες θέσεις δεν μπορεί να ξεπερνούν τη χωρητικότητα.")
        self.arrival_slot = arrival_slot
        self.capacity = capacity
        self.reserved_seats = reserved_seats

    @property
    def free_seats(self) -> int:
        return self.capacity - self.reserved_seats

    def reserve(self, guest_count: GuestCount) -> None:
        if guest_count.value > self.free_seats:
            raise NotEnoughSeatsError("Δεν υπάρχει διαθέσιμες θέσεις για τη κράτησή.")
        self.reserved_seats += guest_count.value

    def release(self, guest_count: GuestCount) -> None:
        if guest_count.value > self.reserved_seats:
            raise ValueError("Ο αριθμός των θέσεων που αποδεσμεύετε είναι μεγαλύτερος από αυτές που έχουν δεσμευτεί.")
        self.reserved_seats -= guest_count.value

    def change_capacity(self, new_capacity: int) -> None:
        if new_capacity < self.reserved_seats:
            raise ValueError("Δεν μπορείτε να μειώσετε τη χωρητικότητα κάτω από τις δεσμευμένες θέσεις.")
        self.capacity = new_capacity
        