from uuid import UUID

from reservations.domain.waitlist_entry import WaitlistEntry
from reservations.domain.repositories import WaitlistRepository
from reservations.application.errors import WaitlistEntryNotFoundError


class CancelWaitlistEntry:
    """
    Use case that cancels the waitlist entry.
    """
    def __init__(self, waitlist_repo: WaitlistRepository):
        self._waitlist_repo = waitlist_repo

    def execute(self, waitlist_entry_id: UUID, surname: str) -> WaitlistEntry:
        """
        Executes the cancellation process:
        1. Find the waitlist entry using its ID and surname.
        2. Checks if there is waitlist entry else raise error.
        3. Cancel the waitlist entry.
        4. Save the changes.
        5. Returns the cancelled waitlist.
        """
        waitlist = self._waitlist_repo.get(waitlist_entry_id)
        given_surname = surname.strip().casefold()
        if (
            waitlist is None or
            given_surname != waitlist.contact.surname.strip().casefold()
        ):
            raise WaitlistEntryNotFoundError(
                "Δεν βρέθηκε αίτηση αναμονής με αυτά τα στοιχεία."
            )
        waitlist.cancel()
        self._waitlist_repo.save(waitlist)
        return waitlist