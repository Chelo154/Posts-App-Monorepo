import pytest

from domain.entities.account import Account
from domain.exceptions.invalid_email_error import InvalidEmailError


class TestAccount:
    def test_creates_account_with_all_fields(self):
        account = Account(
            email="user@test.com",
            password="H4ckM3XS097**",
            username="userTest",
            name="John",
            surname="Doe",
            country="USA",
        )

        assert str(account.email) == "user@test.com"
        assert account.user.username == "userTest"
        assert account.user.name == "John"
        assert account.user.surname == "Doe"
        assert account.user.country == "USA"

    def test_validate_credentials_with_correct_data(self):
        account = Account(
            email="user@test.com",
            password="H4ckM3XS097**",
            username="userTest",
            name="John",
            surname="Doe",
            country="USA",
        )

        assert account.validate_credentials("user@test.com", "H4ckM3XS097**") is True

    def test_validate_credentials_with_wrong_password(self):
        account = Account(
            email="user@test.com",
            password="H4ckM3XS097**",
            username="userTest",
            name="John",
            surname="Doe",
            country="USA",
        )

        assert account.validate_credentials("user@test.com", "wrong") is False

    def test_raises_on_invalid_email(self):
        with pytest.raises(InvalidEmailError):
            Account(
                email="user-test.com",
                password="H4ckM3XS097**",
                username="userTest",
                name="John",
                surname="Doe",
                country="USA",
            )
