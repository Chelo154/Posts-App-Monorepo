import pytest

from domain.entities.user import User
from domain.exceptions.invalid_user_error import InvalidUserError


class TestUser:
    def test_creates_user_with_valid_fields(self):
        user = User("userTest", "John", "Doe", "USA")

        assert user.username == "userTest"
        assert user.name == "John"
        assert user.surname == "Doe"
        assert user.country == "USA"

    def test_raises_on_empty_username(self):
        with pytest.raises(InvalidUserError, match="username"):
            User("", "John", "Doe", "USA")

    def test_raises_on_empty_name(self):
        with pytest.raises(InvalidUserError, match="name"):
            User("userTest", "", "Doe", "USA")

    def test_raises_on_empty_surname(self):
        with pytest.raises(InvalidUserError, match="surname"):
            User("userTest", "John", "", "USA")

    def test_raises_on_empty_country(self):
        with pytest.raises(InvalidUserError, match="country"):
            User("userTest", "John", "Doe", "")

    def test_raises_on_whitespace_only_username(self):
        with pytest.raises(InvalidUserError, match="username"):
            User("   ", "John", "Doe", "USA")
