from fastapi import FastAPI
from reservations.api.routers.availability import router


app = FastAPI(title="Restaurant Reservations")

app.include_router(router)


@app.get("/health")
def health_check() -> dict[str, str]:
    """
    A function that when we go to the endpoint /health returns a simple status to show that the API is running.
    """
    return {"status": "ok"}