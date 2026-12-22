from uuid import UUID
from reservations.domain.availability import Availability
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.waitlist_entry import WaitlistStatus
from reservations.infrastructure.sql_repositories import (
    SqlAvailabilityRepository,
    SqlWaitlistRepository
)


def test_join_waitlist_returns_201(client, session, reservation_time):
    """Join the waitlist when the slot has no free seats."""
    arrival_slot = ArrivalSlot(reservation_time)
    availability = Availability(arrival_slot, 50, 45)
    availability_repo = SqlAvailabilityRepository(session)
    availability_repo.save(availability)
    session.commit()

    payload = {
        "surname": "Παπαδοπούλου",
        "firstname": "Μαρία",
        "email": "papadopoulou@example.com",
        "phone": "6979999999",
        "arrival_slot": reservation_time.isoformat(),
        "guest_count": 8,
    }

    response = client.post("/waitlist", json=payload)
    message = response.json()

    assert response.status_code == 201
    assert message["surname"] == "Παπαδοπούλου"
    assert message["firstname"] == "Μαρία"
    assert message["guest_count"] == 8
    assert message["arrival_slot"] == reservation_time.isoformat()
    assert message["status"] == "WAITING"

    waitlist_repo = SqlWaitlistRepository(session)
    saved_waitlist = waitlist_repo.get(UUID(message["id"]))

    assert saved_waitlist.status == WaitlistStatus.WAITING
    assert saved_waitlist.guest_count.value == 8


def test_join_waitlist_invalid_phone_returns_422(client):
    """Reject joining the waitlist with an invalid phone."""
    payload = {
        "arrival_slot": "2027-12-20T21:00",
        "guest_count": 5,
        "surname": "Παπαδοπούλου",
        "firstname": "Μαρία",
        "email": "papadopoulou@example.com",
        "phone": "697999999",
    }

    response = client.post("/waitlist", json=payload)

    assert response.status_code == 422
    assert response.json() == {
        "detail": (
            "Μη έγκυρο τηλέφωνο. "
            "Το τηλέφωνο θα πρέπει να αποτελείται από 10 ψηφία."
        )
    }


def test_join_waitlist_not_allowed_returns_403(
    client, session, reservation_time
):
    """Reject joining the waitlist when online booking is not allowed."""
    arrival_slot = ArrivalSlot(reservation_time)
    availability = Availability(arrival_slot, 50, 45)
    availability_repo = SqlAvailabilityRepository(session)
    availability_repo.save(availability)
    session.commit()

    payload = {
        "surname": "Παπαδοπούλου",
        "firstname": "Μαρία",
        "email": "papadopoulou@example.com",
        "phone": "6979999999",
        "arrival_slot": reservation_time.isoformat(),
        "guest_count": 101,
    }

    response = client.post("/waitlist", json=payload)

    assert response.status_code == 403
    assert response.json() == {
        "detail": (
            "Οι online κρατήσεις είναι μέχρι 100. "
            "Για κρατήσεις περισσότερων ατόμων, επικοινωνήστε με το κατάστημα. "
            "Το τηλέφωνο: 2102000000"
        )
    }
    assert availability_repo.get(arrival_slot).reserved_seats == 45


def test_join_waitlist_no_availability_returns_404(client, reservation_time):
    """Reject joining the waitlist when the slot has no availability."""
    payload = {
        "surname": "Παπαδοπούλου",
        "firstname": "Μαρία",
        "email": "papadopoulou@example.com",
        "phone": "6979999999",
        "arrival_slot": reservation_time.isoformat(),
        "guest_count": 8,
    }

    response = client.post("/waitlist", json=payload)

    assert response.status_code == 404
    assert response.json() == {
        "detail": (
            "Δεν υπάρχει διαθεσιμότητα για την ώρα που επιλέξατε."
        )
    }


def test_join_waitlist_seats_available_returns_409(
    client, session, reservation_time
):
    """Reject joining the waitlist when the guests fit in the slot."""
    arrival_slot = ArrivalSlot(reservation_time)
    availability = Availability(arrival_slot, 50, 45)
    availability_repo = SqlAvailabilityRepository(session)
    availability_repo.save(availability)
    session.commit()

    payload = {
        "surname": "Παπαδοπούλου",
        "firstname": "Μαρία",
        "email": "papadopoulou@example.com",
        "phone": "6979999999",
        "arrival_slot": reservation_time.isoformat(),
        "guest_count": 5,
    }

    response = client.post("/waitlist", json=payload)

    assert response.status_code == 409
    assert response.json() == {
        "detail": "Υπάρχουν επαρκείς θέσεις για κράτηση."
    }
    assert availability_repo.get(arrival_slot).reserved_seats == 45