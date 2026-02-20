import re

from domain.exceptions.invalid_email_error import InvalidEmailError


class Email:
    _EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")

    def __init__(self, value: str):
        self._assert_valid_email(value)
        self._value = value

    def matches(self, value: str) -> bool:
        return self._value == value

    def _assert_valid_email(self, value: str) -> None:
        if not self._EMAIL_REGEX.match(value):
            raise InvalidEmailError(value)

    def __str__(self) -> str:
        return self._value

    def __repr__(self) -> str:
        return f"Email({self._value!r})"
