import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.routes.auth_routes import create_auth_routes
from app.service.auth_service import AuthService
from infra.in_memory_accounts_repository import InMemoryAccountsRepository
from infra.in_memory_user_repository import InMemoryUserRepository


TEST_SECRET_KEY = "test-secret-key-for-unit-tests-only"


@pytest.fixture
def client() -> TestClient:
    accounts_repo = InMemoryAccountsRepository()
    user_repo = InMemoryUserRepository()
    auth_service = AuthService(accounts_repo, user_repo, TEST_SECRET_KEY)

    test_app = FastAPI()
    test_app.include_router(create_auth_routes(auth_service))

    return TestClient(test_app)


def _valid_payload(**overrides: str) -> dict:
    data = {
        "email": "user@test.com",
        "password": "H4ckM3XS097**",
        "username": "userTest",
        "name": "John",
        "surname": "Doe",
        "country": "USA",
    }
    data.update(overrides)
    return data


class TestAuthAPI:
    def test_scenario_1_happy_path(self, client: TestClient):
        """Registration completes successfully with valid data."""
        response = client.post("/auth/register", json=_valid_payload())

        assert response.status_code == 201
        assert response.json()["message"] == "Registration completed successfully"

    def test_scenario_2_invalid_email(self, client: TestClient):
        """Registration fails due to an invalid email."""
        response = client.post(
            "/auth/register", json=_valid_payload(email="user-test.com")
        )

        assert response.status_code == 400
        assert "not a valid email" in response.json()["error"]

    def test_scenario_3_missing_email(self, client: TestClient):
        """Registration fails when email is missing."""
        payload = _valid_payload()
        del payload["email"]
        response = client.post("/auth/register", json=payload)

        assert response.status_code == 400
        assert "not a valid email" in response.json()["error"]

    def test_scenario_3_missing_password(self, client: TestClient):
        """Registration fails when password is missing."""
        payload = _valid_payload()
        del payload["password"]
        response = client.post("/auth/register", json=payload)

        assert response.status_code == 400
        assert "Password cannot be empty" in response.json()["error"]

    def test_scenario_3_missing_username(self, client: TestClient):
        """Registration fails when username is missing."""
        payload = _valid_payload()
        del payload["username"]
        response = client.post("/auth/register", json=payload)

        assert response.status_code == 400
        assert "cannot be empty" in response.json()["error"]

    def test_scenario_4_already_registered_email(self, client: TestClient):
        """Registration fails because there is already a registered user with the same email."""
        client.post("/auth/register", json=_valid_payload())

        response = client.post(
            "/auth/register",
            json=_valid_payload(username="newUser", name="Jane", surname="Dolly"),
        )

        assert response.status_code == 409
        assert "already registered" in response.json()["error"]

    def test_scenario_5_already_registered_username(self, client: TestClient):
        """Registration fails because there is already a user registered with the same username."""
        client.post("/auth/register", json=_valid_payload())

        response = client.post(
            "/auth/register",
            json=_valid_payload(
                email="jane.dolly@test.com", name="Jane", surname="Dolly"
            ),
        )

        assert response.status_code == 409
        assert "already registered" in response.json()["error"]


def _login_payload(**overrides: str) -> dict:
    return {
        "email": overrides.get("email", "user@test.com"),
        "password": overrides.get("password", "H4ckM3XS097**"),
    }


class TestLoginAPI:
    def _register_user(self, client: TestClient) -> None:
        client.post("/auth/register", json=_valid_payload())

    def test_scenario_1_successful_login(self, client: TestClient):
        """Login succeeds and returns a session token."""
        self._register_user(client)

        response = client.post("/auth/login", json=_login_payload())

        assert response.status_code == 200
        assert "token" in response.json()
        assert len(response.json()["token"]) > 0

    def test_scenario_2_invalid_user(self, client: TestClient):
        """Login fails when the email does not match any account."""
        self._register_user(client)

        response = client.post(
            "/auth/login", json=_login_payload(email="wrong@test.com")
        )

        assert response.status_code == 401
        assert response.json()["error"] == "Invalid User or Password"

    def test_scenario_3_invalid_password(self, client: TestClient):
        """Login fails when the password is incorrect."""
        self._register_user(client)

        response = client.post("/auth/login", json=_login_payload(password="wrong"))

        assert response.status_code == 401
        assert response.json()["error"] == "Invalid User or Password"
