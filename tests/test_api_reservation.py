def test_create_reservation_returns_422_for_invalid_phone(client):
    """Return 422 when the phone is invalid."""
    payload = {
        "arrival_slot": "2026-12-20T21:00",
        "guest_count": 5,
        "surname": "Παπαδοπούλου",
        "firstname": "Μαρία",
        "email": "papadopoulou@example.com",
        "phone": "697999999",
    }

    response = client.post("/reservations", json=payload)

    assert response.status_code == 422
    assert response.json() == {
        "detail": "Μη έγκυρο τηλέφωνο. Το τηλέφωνο θα πρέπει να αποτελείται από 10 ψηφία."
        }