import pytest

from app.exceptions.email_already_registered_error import EmailAlreadyRegisteredError
from app.exceptions.invalid_credentials_error import InvalidCredentialsError
from app.exceptions.username_already_registered_error import (
    UsernameAlreadyRegisteredError,
)
from app.request.login_request import LoginRequest
from app.request.registration_request import RegistrationRequest
from app.service.auth_service import AuthService
from domain.exceptions.invalid_email_error import InvalidEmailError
from domain.exceptions.invalid_password_error import InvalidPasswordError
from domain.exceptions.invalid_user_error import InvalidUserError
from infra.in_memory_accounts_repository import InMemoryAccountsRepository
from infra.in_memory_user_repository import InMemoryUserRepository


TEST_SECRET_KEY = "test-secret-key-for-unit-tests-only"


def _make_service() -> AuthService:
    return AuthService(
        InMemoryAccountsRepository(), InMemoryUserRepository(), TEST_SECRET_KEY
    )


def _valid_request(**overrides: str) -> RegistrationRequest:
    data: dict = {
        "email": "user@test.com",
        "password": "H4ckM3XS097**",
        "username": "userTest",
        "name": "John",
        "surname": "Doe",
        "country": "USA",
    }
    data.update(overrides)
    return RegistrationRequest(**data)


class TestAuthServiceRegister:
    def test_scenario_1_happy_path(self):
        """Registration completes successfully with valid data."""
        service = _make_service()
        response = service.register(_valid_request())

        assert response["message"] == "Registration completed successfully"

    def test_scenario_2_invalid_email(self):
        """Registration fails due to an invalid email."""
        service = _make_service()

        with pytest.raises(InvalidEmailError):
            service.register(_valid_request(email="user-test.com"))

    def test_scenario_3_missing_email(self):
        """Registration fails when email is missing."""
        service = _make_service()

        with pytest.raises(InvalidEmailError):
            service.register(_valid_request(email=""))

    def test_scenario_3_missing_password(self):
        """Registration fails when password is missing."""
        service = _make_service()

        with pytest.raises(InvalidPasswordError):
            service.register(_valid_request(password=""))

    def test_scenario_3_missing_username(self):
        """Registration fails when username is missing."""
        service = _make_service()

        with pytest.raises(InvalidUserError):
            service.register(_valid_request(username=""))

    def test_scenario_3_missing_name(self):
        """Registration fails when name is missing."""
        service = _make_service()

        with pytest.raises(InvalidUserError):
            service.register(_valid_request(name=""))

    def test_scenario_3_missing_surname(self):
        """Registration fails when surname is missing."""
        service = _make_service()

        with pytest.raises(InvalidUserError):
            service.register(_valid_request(surname=""))

    def test_scenario_3_missing_country(self):
        """Registration fails when country is missing."""
        service = _make_service()

        with pytest.raises(InvalidUserError):
            service.register(_valid_request(country=""))

    def test_scenario_4_already_registered_email(self):
        """Registration fails because there is already a registered user with the same email."""
        service = _make_service()
        service.register(_valid_request())

        with pytest.raises(EmailAlreadyRegisteredError):
            service.register(
                _valid_request(username="newUser", name="Jane", surname="Dolly")
            )

    def test_scenario_5_already_registered_username(self):
        """Registration fails because there is already a user registered with the same username."""
        service = _make_service()
        service.register(_valid_request())

        with pytest.raises(UsernameAlreadyRegisteredError):
            service.register(
                _valid_request(
                    email="jane.dolly@test.com", name="Jane", surname="Dolly"
                )
            )


def _login_request(**overrides: str) -> LoginRequest:
    data: dict = {
        "email": "user@test.com",
        "password": "H4ckM3XS097**",
    }
    data.update(overrides)
    return LoginRequest(**data)


class TestAuthServiceLogin:
    def _service_with_registered_user(self) -> AuthService:
        service = _make_service()
        service.register(_valid_request())
        return service

    def test_scenario_1_successful_login(self):
        """Login succeeds and returns a session token."""
        service = self._service_with_registered_user()

        response = service.login(_login_request())

        assert "token" in response
        assert isinstance(response["token"], str)
        assert len(response["token"]) > 0

    def test_scenario_2_invalid_user(self):
        """Login fails when the email does not match any account."""
        service = self._service_with_registered_user()

        with pytest.raises(InvalidCredentialsError):
            service.login(_login_request(email="wrong@test.com"))

    def test_scenario_3_invalid_password(self):
        """Login fails when the password is incorrect."""
        service = self._service_with_registered_user()

        with pytest.raises(InvalidCredentialsError):
            service.login(_login_request(password="wrong"))
