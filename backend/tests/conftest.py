import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine

from app.db import get_session
from app.main import app
from app.models.offer import Merchant
from app.services.recommendation import RecommendationService

TEST_DATABASE_URL = "sqlite://"
_engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})


@pytest.fixture(autouse=True)
def _setup_database(monkeypatch):
    SQLModel.metadata.drop_all(_engine)
    SQLModel.metadata.create_all(_engine)

    def override_get_session():
        with Session(_engine) as session:
            yield session

    monkeypatch.setattr("app.db.get_engine", lambda: _engine)
    app.dependency_overrides[get_session] = override_get_session
    service = RecommendationService()
    monkeypatch.setattr("app.services.recommendation.get_recommendation_service", lambda: service)
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def session() -> Session:
    with Session(_engine) as session:
        yield session


@pytest.fixture
def merchant(client: TestClient) -> Merchant:
    with Session(_engine) as session:
        merchant = Merchant(name="Acme", contact_email="sales@acme.com")
        session.add(merchant)
        session.commit()
        session.refresh(merchant)
        return merchant
