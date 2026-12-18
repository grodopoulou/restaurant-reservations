from fastapi import FastAPI
from reservations.api.routers import availability, reservation


app = FastAPI(title="Restaurant Reservations")

app.include_router(availability.router)
app.include_router(reservation.router)


@app.get("/health")
def health_check() -> dict[str, str]:
    """
    A function that when we go to the endpoint /health returns a simple status to show that the API is running.
    """
    return {"status": "ok"}