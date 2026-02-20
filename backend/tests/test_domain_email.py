import pytest

from domain.exceptions.invalid_email_error import InvalidEmailError
from domain.valueobjects.email import Email


class TestEmail:
    def test_creates_valid_email(self):
        email = Email("user@test.com")
        assert str(email) == "user@test.com"

    def test_matches_same_value(self):
        email = Email("user@test.com")
        assert email.matches("user@test.com") is True

    def test_does_not_match_different_value(self):
        email = Email("user@test.com")
        assert email.matches("other@test.com") is False

    def test_raises_on_missing_at_symbol(self):
        with pytest.raises(InvalidEmailError):
            Email("user-test.com")

    def test_raises_on_missing_domain(self):
        with pytest.raises(InvalidEmailError):
            Email("user@")

    def test_raises_on_empty_string(self):
        with pytest.raises(InvalidEmailError):
            Email("")
