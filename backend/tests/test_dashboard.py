import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import hash_password
from app.database import Base, get_db
from app.main import app
from app.models import User

from tests.db_sync import use_test_database

SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture()
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with use_test_database(engine, TestingSessionLocal):
        with TestClient(app) as test_client:
            db_session.expire_all()
            yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def test_user(db_session):
    user = User(
        username="testuser",
        hashed_password=hash_password("password123"),
        role="user",
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def _get_token(client, test_user):
    response = client.post(
        "/api/auth/login",
        json={
            "username": "testuser",
            "password": "password123",
            "enterprise_code": "江西中软",
        },
    )
    return response.json()["access_token"]


def test_dashboard_without_token(client):
    response = client.get("/api/dashboard")
    assert response.status_code == 403


def test_dashboard_with_valid_token(client, test_user):
    token = _get_token(client, test_user)
    response = client.get(
        "/api/dashboard",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()

    assert len(data["stats"]) == 4
    assert data["stats"][0]["key"] == "pending_orders"
    assert len(data["production_trend"]) == 7
    # lifespan 种子数据含多类工单状态（含 cancelled 等），条数随种子而变
    assert len(data["work_order_status"]) >= 4
    assert sum(item["count"] for item in data["work_order_status"]) > 0
    for item in data["work_order_status"]:
        assert item["status"]
        assert item["count"] >= 0

    assert len(data["todos"]) == 5
    assert data["todos"][0]["priority"] in ("high", "medium", "low")

    mfg = data["manufacturing"]
    assert mfg["monthly_output"] > 0
    assert mfg["daily_current"] > 0
    assert mfg["daily_target"] >= mfg["daily_current"]
    assert 0 <= mfg["anomaly_percent"] <= 100
    assert mfg["production_trend_value"] == float(mfg["daily_current"])
    assert len(mfg["hourly_bars"]) == 12
    assert mfg["hourly_stats"]["production_time"]
    assert mfg["hourly_stats"]["daily_output"] == mfg["daily_current"]
