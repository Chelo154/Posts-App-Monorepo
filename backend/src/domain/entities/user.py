from __future__ import annotations

from domain.exceptions.invalid_user_error import InvalidUserError


class User:
    def __init__(self, username: str, name: str, surname: str, country: str):
        self._assert_fields_not_empty(
            username=username, name=name, surname=surname, country=country
        )
        self._username = username
        self._name = name
        self._surname = surname
        self._country = country

    def _assert_fields_not_empty(self, **fields: str) -> None:
        for field_name, value in fields.items():
            if not value or not value.strip():
                raise InvalidUserError(field_name)

    @property
    def username(self) -> str:
        return self._username

    @property
    def name(self) -> str:
        return self._name

    @property
    def surname(self) -> str:
        return self._surname

    @property
    def country(self) -> str:
        return self._country

    def post(
        self,
        content: str,
        *,
        replies_to: Post | None = None,
        quotes: Post | None = None,
    ) -> Post:
        from domain.entities.post import Post

        return Post(content=content, author=self, replies_to=replies_to, quotes=quotes)


    def __eq__(self, other: object) -> bool:
        if not isinstance(other, User):
            return NotImplemented
        return self.username == other.username
