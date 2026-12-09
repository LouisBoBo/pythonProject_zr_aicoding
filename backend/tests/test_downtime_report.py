"""停机报表 /api/reports/equipment-downtime 接口。"""

from datetime import date, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import hash_password
from app.database import Base, get_db
from app.main import app
from app.models import Equipment, EquipmentRuntimeLog, User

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
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def auth_headers(client, db_session):
    user = User(
        username="downtime_report_user",
        hashed_password=hash_password("password123"),
        role="user",
    )
    db_session.add(user)
    db_session.commit()
    response = client.post(
        "/api/auth/login",
        json={"username": "downtime_report_user", "password": "password123"},
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_downtime_report_requires_auth(client):
    for url in ("/api/reports/equipment-downtime", "/api/reports/equipment-downtime/filters"):
        assert client.get(url).status_code in (401, 403)


def test_downtime_report_with_data_summary(client, auth_headers, db_session):
    today = date.today()
    eq = Equipment(
        equipment_code="EQ-DT-RPT-01",
        name="测试设备",
        department="注塑车间",
        status="运行",
    )
    db_session.add(eq)
    db_session.flush()
    start = datetime(today.year, today.month, today.day, 10, 0, 0)
    db_session.add(
        EquipmentRuntimeLog(
            equipment_id=eq.id,
            start_at=start,
            end_at=start + timedelta(hours=2),
            status="停机",
            runtime_hours=2.0,
            downtime_reason="故障停机",
        )
    )
    db_session.commit()

    response = client.get("/api/reports/equipment-downtime", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["summary"]["event_count"] == 1
    assert data["summary"]["total_duration_hours"] == 2.0
    assert data["total"] == 1
    assert data["items"][0]["equipment_code"] == "EQ-DT-RPT-01"


def test_downtime_report_empty(client, auth_headers):
    response = client.get("/api/reports/equipment-downtime", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert data["items"] == []
    assert data["summary"]["event_count"] == 0
    assert data["summary"]["total_duration_hours"] == 0
    assert data["top_equipment"] == []


def test_downtime_report_excludes_non_downtime_status(client, auth_headers, db_session):
    today = date.today()
    eq = Equipment(
        equipment_code="EQ-DT-RUN-01",
        name="运行设备",
        department="装配车间",
        status="运行",
    )
    db_session.add(eq)
    db_session.flush()
    start = datetime(today.year, today.month, today.day, 8, 0, 0)
    db_session.add(
        EquipmentRuntimeLog(
            equipment_id=eq.id,
            start_at=start,
            end_at=start + timedelta(hours=3),
            status="运行",
            runtime_hours=3.0,
        )
    )
    db_session.commit()

    data = client.get("/api/reports/equipment-downtime", headers=auth_headers).json()
    assert data["summary"]["event_count"] == 0


def test_downtime_report_swapped_date_range(client, auth_headers, db_session):
    today = date.today()
    eq = Equipment(
        equipment_code="EQ-DT-DATE-01",
        name="日期设备",
        department="注塑车间",
        status="运行",
    )
    db_session.add(eq)
    db_session.flush()
    start = datetime(today.year, today.month, today.day, 9, 0, 0)
    db_session.add(
        EquipmentRuntimeLog(
            equipment_id=eq.id,
            start_at=start,
            end_at=start + timedelta(hours=1),
            status="停机",
            runtime_hours=1.0,
            downtime_reason="故障停机",
        )
    )
    db_session.commit()
    earlier = today - timedelta(days=10)
    response = client.get(
        f"/api/reports/equipment-downtime?date_from={today}&date_to={earlier}",
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["summary"]["event_count"] == 1


def test_downtime_duration_fallback_without_runtime_hours(client, auth_headers, db_session):
    today = date.today()
    eq = Equipment(
        equipment_code="EQ-DT-DUR-01",
        name="时长设备",
        department="装配车间",
        status="运行",
    )
    db_session.add(eq)
    db_session.flush()
    start = datetime(today.year, today.month, today.day, 9, 0, 0)
    end = start + timedelta(hours=1, minutes=30)
    db_session.add(
        EquipmentRuntimeLog(
            equipment_id=eq.id,
            start_at=start,
            end_at=end,
            status="停机",
            runtime_hours=0,
            downtime_reason="故障停机",
        )
    )
    db_session.commit()
    data = client.get("/api/reports/equipment-downtime", headers=auth_headers).json()
    assert data["summary"]["total_duration_hours"] == 1.5
def test_downtime_report_rejects_oversized_date_range(client, auth_headers):
    today = date.today()
    too_old = today - timedelta(days=400)
    response = client.get(
        f"/api/reports/equipment-downtime?date_from={too_old}&date_to={today}",
        headers=auth_headers,
    )
    assert response.status_code == 400
    assert "366" in response.json()["detail"]
