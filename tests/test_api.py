"""
tests/test_api.py
Run: pytest tests/ -v
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db

# ── In-memory SQLite for tests ─────────────────────────────────────────────────
TEST_DB_URL = "sqlite:///./test_airiq.db"
test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True, scope="session")
def setup_db():
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


# ── Helpers ────────────────────────────────────────────────────────────────────
def register_and_login(client, email, password, role="viewer", name="Test User"):
    client.post("/auth/register", json={"name": name, "email": email, "password": password, "role": role})
    res = client.post("/auth/login", json={"email": email, "password": password})
    return res.json()["access_token"]


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


# ── Auth Tests ─────────────────────────────────────────────────────────────────
class TestAuth:
    def test_register_success(self, client):
        res = client.post("/auth/register", json={
            "name": "Alice", "email": "alice@test.com",
            "password": "Pass@123", "role": "viewer"
        })
        assert res.status_code == 201
        assert res.json()["email"] == "alice@test.com"

    def test_register_duplicate_email(self, client):
        client.post("/auth/register", json={"name": "Bob", "email": "bob@test.com", "password": "Pass@123"})
        res = client.post("/auth/register", json={"name": "Bob2", "email": "bob@test.com", "password": "Pass@123"})
        assert res.status_code == 400

    def test_login_success(self, client):
        client.post("/auth/register", json={"name": "Carol", "email": "carol@test.com", "password": "Pass@123"})
        res = client.post("/auth/login", json={"email": "carol@test.com", "password": "Pass@123"})
        assert res.status_code == 200
        assert "access_token" in res.json()

    def test_login_wrong_password(self, client):
        res = client.post("/auth/login", json={"email": "alice@test.com", "password": "wrong"})
        assert res.status_code == 401

    def test_invalid_role_rejected(self, client):
        res = client.post("/auth/register", json={
            "name": "X", "email": "x@test.com", "password": "Pass@123", "role": "superuser"
        })
        assert res.status_code == 422


# ── RBAC Tests ─────────────────────────────────────────────────────────────────
class TestRBAC:
    def test_viewer_cannot_create_record(self, client):
        token = register_and_login(client, "viewer1@test.com", "Pass@123", role="viewer")
        res = client.post("/records/", headers=auth_header(token), json={
            "aqi": 100, "pollutant": "PM2.5", "location": "Delhi", "date": "2024-03-01"
        })
        assert res.status_code == 403

    def test_analyst_can_create_record(self, client):
        token = register_and_login(client, "analyst1@test.com", "Pass@123", role="analyst", name="Analyst")
        res = client.post("/records/", headers=auth_header(token), json={
            "aqi": 150, "pollutant": "NO2", "location": "Mumbai", "date": "2024-03-01"
        })
        assert res.status_code == 201

    def test_viewer_cannot_delete_record(self, client):
        token = register_and_login(client, "viewer2@test.com", "Pass@123", role="viewer")
        res = client.delete("/records/1", headers=auth_header(token))
        assert res.status_code == 403

    def test_viewer_cannot_manage_users(self, client):
        token = register_and_login(client, "viewer3@test.com", "Pass@123", role="viewer")
        res = client.get("/users/", headers=auth_header(token))
        assert res.status_code == 403

    def test_unauthenticated_cannot_access_records(self, client):
        res = client.get("/records/")
        assert res.status_code == 401


# ── Record CRUD Tests ──────────────────────────────────────────────────────────
class TestRecords:
    @pytest.fixture(autouse=True)
    def analyst_token(self, client):
        self.token = register_and_login(client, "analyst2@test.com", "Pass@123", role="analyst", name="A2")

    def test_create_record(self, client):
        res = client.post("/records/", headers=auth_header(self.token), json={
            "aqi": 200, "pollutant": "PM2.5", "location": "Bengaluru", "date": "2024-04-01"
        })
        assert res.status_code == 201
        data = res.json()
        assert data["category"] == "Moderate"
        assert data["location"] == "Bengaluru"

    def test_aqi_validation_out_of_range(self, client):
        res = client.post("/records/", headers=auth_header(self.token), json={
            "aqi": 600, "pollutant": "CO", "location": "Pune", "date": "2024-04-01"
        })
        assert res.status_code == 422

    def test_empty_location_rejected(self, client):
        res = client.post("/records/", headers=auth_header(self.token), json={
            "aqi": 100, "pollutant": "CO", "location": "   ", "date": "2024-04-01"
        })
        assert res.status_code == 422

    def test_list_records(self, client):
        res = client.get("/records/", headers=auth_header(self.token))
        assert res.status_code == 200
        assert isinstance(res.json(), list)

    def test_filter_by_location(self, client):
        res = client.get("/records/?location=Bengaluru", headers=auth_header(self.token))
        assert res.status_code == 200
        for r in res.json():
            assert "bengaluru" in r["location"].lower()

    def test_pagination(self, client):
        res = client.get("/records/?page=1&limit=2", headers=auth_header(self.token))
        assert res.status_code == 200
        assert len(res.json()) <= 2

    def test_record_not_found(self, client):
        res = client.get("/records/99999", headers=auth_header(self.token))
        assert res.status_code == 404


# ── Dashboard Tests ────────────────────────────────────────────────────────────
class TestDashboard:
    @pytest.fixture(autouse=True)
    def viewer_token(self, client):
        self.token = register_and_login(client, "dashviewer@test.com", "Pass@123", role="viewer", name="DV")

    def test_average_aqi(self, client):
        res = client.get("/dashboard/average-aqi", headers=auth_header(self.token))
        assert res.status_code == 200
        assert "average_aqi" in res.json()

    def test_pollutant_distribution(self, client):
        res = client.get("/dashboard/pollutant-distribution", headers=auth_header(self.token))
        assert res.status_code == 200
        assert isinstance(res.json(), dict)

    def test_location_summary(self, client):
        res = client.get("/dashboard/location-summary", headers=auth_header(self.token))
        assert res.status_code == 200

    def test_monthly_trend(self, client):
        res = client.get("/dashboard/monthly-trend", headers=auth_header(self.token))
        assert res.status_code == 200
