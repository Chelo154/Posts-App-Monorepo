import pytest

from domain.exceptions.invalid_password_error import InvalidPasswordError
from domain.valueobjects.password import Password


class TestPassword:
    def test_hashes_on_creation(self):
        password = Password("H4ckM3XS097**")
        assert password.matches("H4ckM3XS097**") is True

    def test_does_not_match_wrong_password(self):
        password = Password("H4ckM3XS097**")
        assert password.matches("wrong") is False

    def test_already_hashed_password(self):
        original = Password("H4ckM3XS097**")
        hashed_value = original._value  # noqa: SLF001

        restored = Password(hashed_value, already_hashed=True)
        assert restored.matches("H4ckM3XS097**") is True

    def test_raises_on_empty_string(self):
        with pytest.raises(InvalidPasswordError):
            Password("")

    def test_raises_on_whitespace_only(self):
        with pytest.raises(InvalidPasswordError):
            Password("   ")
