from sqlalchemy.orm import Session
from reservations.infrastructure.database.engine import engine


def get_session():
    """Yield a database session for one request and close it afterwards."""
    with Session(engine) as session:
        yield session