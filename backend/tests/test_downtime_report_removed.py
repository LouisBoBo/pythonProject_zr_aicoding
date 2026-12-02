import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import hash_password
from app.database import Base, get_db
from app.main import app
from app.models import User

SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

_DOWNTIME_REPORT_PREFIX = "equipment-downtime"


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
        username="admin_downtime_rm",
        hashed_password=hash_password("test123"),
        role="admin",
    )
    db_session.add(user)
    db_session.commit()
    resp = client.post(
        "/api/auth/login",
        json={"username": "admin_downtime_rm", "password": "test123"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _iter_route_paths():
    for route in app.routes:
        path = getattr(route, "path", None)
        if path:
            yield path


def test_equipment_downtime_report_routes_not_registered():
    paths = list(_iter_route_paths())
    assert not any(_DOWNTIME_REPORT_PREFIX in p for p in paths)


@pytest.mark.parametrize(
    "url",
    [
        "/api/reports/equipment-downtime",
        "/api/reports/equipment-downtime/filters",
        "/api/reports/equipment-downtime/export",
    ],
)
def test_equipment_downtime_report_endpoints_return_404(client, auth_headers, url):
    response = client.get(url, headers=auth_headers)
    assert response.status_code == 404