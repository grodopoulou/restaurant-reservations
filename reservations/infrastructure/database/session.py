from sqlalchemy.orm import Session
from reservations.infrastructure.database import engine


def get_session():
    with Session(engine) as session:
        yield session