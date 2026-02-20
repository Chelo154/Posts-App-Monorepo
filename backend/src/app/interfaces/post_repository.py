from abc import ABC, abstractmethod

from domain.entities.post import Post


class PostRepository(ABC):
    @abstractmethod
    def save(self, post: Post) -> None: ...

    @abstractmethod
    def find_by_id(self, post_id: str) -> Post | None: ...

    @abstractmethod
    def delete(self, post_id: str) -> None: ...

    @abstractmethod
    def find_latest(self, limit: int = 20) -> list[Post]: ...

    @abstractmethod
    def find_replies(self, post_id: str) -> list[Post]: ...
