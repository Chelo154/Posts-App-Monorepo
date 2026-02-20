from __future__ import annotations

from ulid import ULID

from domain.entities.user import User
from domain.exceptions.invalid_post_error import InvalidPostError


class Post:
    def __init__(
        self,
        content: str,
        author: User,
        *,
        id: str | None = None,
        replies_to: Post | None = None,
        quotes: Post | None = None,
    ):
        self._assert_content_not_empty(content)
        self._id = id if id is not None else str(ULID())
        self._content = content
        self._author = author
        self._replies_to = replies_to
        self._quotes = quotes

    def _assert_content_not_empty(self, content: str) -> None:
        if not content or not content.strip():
            raise InvalidPostError("content cannot be empty")


    def belongs_to(self, author: User) -> bool:
        return self._author == author

    @property
    def id(self) -> str:
        return self._id

    @property
    def content(self) -> str:
        return self._content

    @property
    def author(self) -> User:
        return self._author

    @property
    def author_username(self) -> str:
        return self._author.username

    @property
    def replies_to(self) -> Post | None:
        return self._replies_to

    @property
    def quotes(self) -> Post | None:
        return self._quotes
