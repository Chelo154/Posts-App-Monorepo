from __future__ import annotations

from domain.entities.user import User
from domain.valueobjects.email import Email
from domain.valueobjects.password import Password


class Account:
    def __init__(
        self,
        email: str,
        password: str,
        username: str,
        name: str,
        surname: str,
        country: str,
    ):
        self._email = Email(email)
        self._password = Password(password)
        self._user = User(username, name, surname, country)

    @classmethod
    def from_persistence(
        cls,
        email: str,
        hashed_password: str,
        username: str,
        name: str,
        surname: str,
        country: str,
    ) -> Account:
        account = object.__new__(cls)
        account._email = Email(email)
        account._password = Password(hashed_password, already_hashed=True)
        account._user = User(username, name, surname, country)
        return account

    @property
    def email(self) -> Email:
        return self._email

    @property
    def password(self) -> Password:
        return self._password

    @property
    def user(self) -> User:
        return self._user

    def validate_credentials(self, email: str, password: str) -> bool:
        return self._email.matches(email) and self._password.matches(password)
