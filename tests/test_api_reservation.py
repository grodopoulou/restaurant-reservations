from uuid import UUID
from reservations.domain.availability import Availability
from reservations.domain.arrival_slot import ArrivalSlot
from reservations.domain.reservation import ReservationStatus
from reservations.infrastructure.sql_repositories import (
    SqlAvailabilityRepository,
    SqlReservationRepository
)


def test_create_reservation_returns_422_for_invalid_phone(client):
    """Return 422 when the phone is invalid."""
    payload = {
        "arrival_slot": "2027-12-20T21:00",
        "guest_count": 5,
        "surname": "Παπαδοπούλου",
        "firstname": "Μαρία",
        "email": "papadopoulou@example.com",
        "phone": "697999999",
    }

    response = client.post("/reservations", json=payload)

    assert response.status_code == 422
    assert response.json() == {
        "detail": (
            "Μη έγκυρο τηλέφωνο. "
            "Το τηλέφωνο θα πρέπει να αποτελείται από 10 ψηφία."
        )
    }


def test_create_reservation_returns_201(client, session, reservation_time):
    """Return 201 and create the reservation when the request is valid."""
    arrival_slot = ArrivalSlot(reservation_time)
    availability = Availability(arrival_slot, 50, 10)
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

    response = client.post("/reservations", json=payload)
    message = response.json()

    assert response.status_code == 201
    assert message["surname"] == "Παπαδοπούλου"
    assert message["firstname"] == "Μαρία"
    assert message["guest_count"] == 5
    assert message["arrival_slot"] == reservation_time.isoformat()
    assert message["status"] == "CONFIRMED"
    assert availability_repo.get(arrival_slot).reserved_seats == 15

    reservation_repo = SqlReservationRepository(session)
    saved_reservation = reservation_repo.get(UUID(message["id"]))

    assert saved_reservation.status.name == "CONFIRMED"
    assert saved_reservation.guest_count.value == 5
    assert saved_reservation.arrival_slot.starts_at.hour == 21
    assert (
        saved_reservation.arrival_slot.starts_at.date() ==
        reservation_time.date()
    )


def test_create_reservation_returns_403_for_too_many_guests(
    client,
    session,
    reservation_time
):
    """Return 403 and keep the seats unchanged for too many guests."""
    arrival_slot = ArrivalSlot(reservation_time)
    availability = Availability(arrival_slot, 50, 10)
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

    response = client.post("/reservations", json=payload)

    assert response.status_code == 403
    assert availability_repo.get(arrival_slot).reserved_seats == 10


def test_create_reservation_returns_404_for_none_availability(
    client,
    session,
    reservation_time
):
    """Return 404 and save nothing when the slot has no availability."""
    payload = {
        "surname": "Παπαδοπούλου",
        "firstname": "Μαρία",
        "email": "papadopoulou@example.com",
        "phone": "6979999999",
        "arrival_slot": reservation_time.isoformat(),
        "guest_count": 10,
    }

    response = client.post("/reservations", json=payload)
    availability_repo = SqlAvailabilityRepository(session)

    assert response.status_code == 404
    assert availability_repo.get(ArrivalSlot(reservation_time)) is None


def test_create_reservation_returns_409_for_not_enough_seats(
    client,
    session,
    reservation_time
):
    """Return 409 and keep the seats unchanged when the guests do not fit."""
    arrival_slot = ArrivalSlot(reservation_time)
    availability = Availability(arrival_slot, 50, 10)
    availability_repo = SqlAvailabilityRepository(session)
    availability_repo.save(availability)
    session.commit()

    payload = {
        "surname": "Παπαδοπούλου",
        "firstname": "Μαρία",
        "email": "papadopoulou@example.com",
        "phone": "6979999999",
        "arrival_slot": reservation_time.isoformat(),
        "guest_count": 45,
    }

    response = client.post("/reservations", json=payload)

    assert response.status_code == 409
    assert response.json() == {
        "detail": (
            "Δεν υπάρχει διαθεσιμότητα για την ώρα που επιλέξατε. "
            "Μπορείτε να μπείτε σε λίστα αναμονής εάν το επιθυμείτε."
        )
    }
    assert availability_repo.get(arrival_slot).reserved_seats == 10


def test_create_reservation_returns_422_for_arrival_slot_with_timezone(client):
    """Return 422 when the arrival slot contains a timezone."""
    payload = {
        "arrival_slot": "2027-12-20T21:00:00+02:00",
        "guest_count": 5,
        "surname": "Παπαδοπούλου",
        "firstname": "Μαρία",
        "email": "papadopoulou@example.com",
        "phone": "6979999999",
    }

    response = client.post("/reservations", json=payload)

    assert response.status_code == 422
    assert response.json() == {
        "detail": "Η ώρα δεν πρέπει να περιέχει ζώνη ώρας."
    }


def test_cancel_reservation_returns_200(client, session, reservation_time):
    """Cancel a reservation and release its seats."""
    arrival_slot = ArrivalSlot(reservation_time)
    availability = Availability(arrival_slot, 50, 10)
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

    reservation_repo = SqlReservationRepository(session)

    response = client.post("/reservations", json=payload)
    message_reservation = response.json()
    saved_reservation = reservation_repo.get(UUID(message_reservation["id"]))
    reservation_id = saved_reservation.id

    response = client.post(
        f"/reservations/{reservation_id}/cancel",
        json={"surname": "Παπαδοπούλου"}
    )

    message_cancelation = response.json()
    cancelled_reservation = reservation_repo.get(UUID(message_reservation["id"]))

    assert response.status_code == 200
    assert message_cancelation["status"] == "CANCELLED"
    assert availability_repo.get(arrival_slot).reserved_seats == 10
    assert cancelled_reservation.status == ReservationStatus.CANCELLED


def test_cancel_reservation_wrong_surname_returns_404(
    client,
    session,
    reservation_time
):
    """Reject cancelling with a wrong surname and keep the reservation."""
    arrival_slot = ArrivalSlot(reservation_time)
    availability = Availability(arrival_slot, 50, 10)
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

    reservation_repo = SqlReservationRepository(session)

    response = client.post("/reservations", json=payload)
    message_reservation = response.json()
    saved_reservation = reservation_repo.get(UUID(message_reservation["id"]))
    reservation_id = saved_reservation.id

    response = client.post(
        f"/reservations/{reservation_id}/cancel",
        json={"surname": "Παπαδόπουλος"}
    )

    cancelled_reservation = reservation_repo.get(UUID(message_reservation["id"]))

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Δεν βρέθηκε κράτηση με αυτά τα στοιχεία."
    }
    assert availability_repo.get(arrival_slot).reserved_seats == 15
    assert cancelled_reservation.status == ReservationStatus.CONFIRMED


def test_cancel_reservation_twice_returns_409(
    client,
    session,
    reservation_time
):
    """Reject a second cancellation without releasing seats again."""
    arrival_slot = ArrivalSlot(reservation_time)
    availability = Availability(arrival_slot, 50, 10)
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

    reservation_repo = SqlReservationRepository(session)

    response = client.post("/reservations", json=payload)
    message_reservation = response.json()
    saved_reservation = reservation_repo.get(UUID(message_reservation["id"]))
    reservation_id = saved_reservation.id

    response = client.post(
        f"/reservations/{reservation_id}/cancel",
        json={"surname": "Παπαδοπούλου"}
    )
    response = client.post(
        f"/reservations/{reservation_id}/cancel",
        json={"surname": "Παπαδοπούλου"}
    )

    cancelled_reservation = reservation_repo.get(UUID(message_reservation["id"]))

    assert response.status_code == 409
    assert response.json() == {
        "detail": "Η κράτηση που ζητήσατε είναι ήδη ακυρωμένη."
    }
    assert availability_repo.get(arrival_slot).reserved_seats == 10
    assert cancelled_reservation.status == ReservationStatus.CANCELLED