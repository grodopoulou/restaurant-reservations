from uuid import UUID
from datetime import date

from reservations.domain.waitlist_entry import WaitlistEntry, WaitlistStatus
from reservations.domain.repositories import WaitlistRepository
from reservations.application.errors import WaitlistEntryNotFoundError


class ListWaitlistEntries:
    """
    Use case that shows the waitlist entries of a specific day.
    """
    def __init__(self, waitlist_repo: WaitlistRepository):
        self._waitlist_repo = waitlist_repo

    def execute(
            self,
            day: date,
            status: WaitlistStatus | None = None
    ) -> list[WaitlistEntry]:
        """
        Executes the process:
            1. Find the waitlist entries given a day.
            2. If status is not given, return all waitlist entries.
            3. If status is given, return this day's waitlist entries having a specific status.
        """
        waitlist = self._waitlist_repo.get_by_date(day)
        if status is None:
            return waitlist
        else:
            return list(filter(lambda item: item.status == status, waitlist))