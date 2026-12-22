from fastapi import FastAPI
from reservations.api.routers import availability, reservation, waitlist


app = FastAPI(title="Restaurant Reservations")

app.include_router(availability.router)
app.include_router(reservation.router)
app.include_router(waitlist.router)


@app.get("/health")
def health_check() -> dict[str, str]:
    """A function to return a status that shows the API is running."""
    return {"status": "ok"}