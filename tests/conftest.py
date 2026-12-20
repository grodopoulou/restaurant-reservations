import pytest
from datetime import datetime, timedelta
from collections.abc import Iterator
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from reservations.infrastructure.orm import Base
from reservations.infrastructure.database.session import get_session
from reservations.api.main import app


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


@pytest.fixture
def client(session: Session) -> Iterator[TestClient]:
    """Yield a test client that uses the session."""
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def reservation_time() -> datetime:
    """Return a reservation time three days ahead at 21:00."""
    in_three_days = datetime.now() + timedelta(days=3)
    return in_three_days.replace(hour=21, minute=0, second=0, microsecond=0)