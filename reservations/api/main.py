from fastapi import FastAPI

app = FastAPI(title="Restaurant Reservations")


@app.get("/health")
def health_check() -> dict[str, str]:
    """A function that when we go to the endpoind /health returns a simple status to show that the API is running."""
    return {"status": "ok"}