"""设备报表 /api/reports/equipment-metrics 接口。"""

from datetime import date, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import hash_password
from app.database import Base, get_db
from app.main import app
from app.models import Equipment, EquipmentOeeSnapshot, EquipmentRuntimeLog, User

SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

METRICS_URLS = (
    "/api/reports/equipment-metrics",
    "/api/reports/equipment-metrics/filters",
    "/api/reports/equipment-metrics/export",
)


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
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def auth_headers(client, db_session):
    user = User(
        username="equipment_metrics_user",
        hashed_password=hash_password("password123"),
        role="user",
    )
    db_session.add(user)
    db_session.commit()
    response = client.post(
        "/api/auth/login",
        json={"username": "equipment_metrics_user", "password": "password123"},
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_equipment_metrics_requires_auth(client):
    for url in METRICS_URLS:
        assert client.get(url).status_code in (401, 403)


def test_equipment_metrics_empty(client, auth_headers):
    response = client.get("/api/reports/equipment-metrics", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert data["items"] == []
    assert data["summary"]["oee"] == 0
    assert data["summary"]["uptime_rate"] == data["summary"]["startup_rate"]


def test_equipment_metrics_with_snapshot_summary(client, auth_headers, db_session):
    today = date.today()
    eq = Equipment(
        equipment_code="EQ-METRICS-01",
        name="指标测试设备",
        department="注塑车间",
        spec_model="注塑机",
        status="运行",
    )
    db_session.add(eq)
    db_session.flush()
    db_session.add(
        EquipmentOeeSnapshot(
            equipment_id=eq.id,
            period_type="day",
            period_start=today,
            availability=90.0,
            performance=95.0,
            quality=98.0,
            oee=83.79,
        )
    )
    start = datetime(today.year, today.month, today.day, 8, 0, 0)
    db_session.add(
        EquipmentRuntimeLog(
            equipment_id=eq.id,
            start_at=start,
            end_at=None,
            status="运行",
            runtime_hours=4.0,
        )
    )
    db_session.commit()

    data = client.get("/api/reports/equipment-metrics", headers=auth_headers).json()
    assert data["total"] >= 1
    assert data["summary"]["availability"] == 90.0
    row = next(item for item in data["items"] if item["equipment_code"] == "EQ-METRICS-01")
    assert row["oee"] == 83.79
    assert any(p.get("uptime_rate") is not None for p in data["trend"])