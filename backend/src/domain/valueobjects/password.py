from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from domain.exceptions.invalid_password_error import InvalidPasswordError


_hasher = PasswordHasher()


class Password:
    def __init__(self, value: str, *, already_hashed: bool = False):
        if already_hashed:
            self._value = value
        else:
            self._assert_not_empty(value)
            self._value = _hasher.hash(value)

    def _assert_not_empty(self, value: str) -> None:
        if not value or not value.strip():
            raise InvalidPasswordError()

    @property
    def hashed_value(self) -> str:
        return self._value

    def matches(self, plain_password: str) -> bool:
        try:
            return _hasher.verify(self._value, plain_password)
        except VerifyMismatchError:
            return False
