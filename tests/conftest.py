import pytest
from collections.abc import Iterator
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import Session
from reservations.infrastructure.orm import Base


@pytest.fixture
def session() -> Iterator[Session]:
    """Yield a session on an empty in-memory reservation database."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
