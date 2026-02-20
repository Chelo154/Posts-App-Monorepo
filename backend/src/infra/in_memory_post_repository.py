from app.interfaces.post_repository import PostRepository
from domain.entities.post import Post


class InMemoryPostRepository(PostRepository):
    def __init__(self) -> None:
        self._posts: dict[str, Post] = {}

    def save(self, post: Post) -> None:
        self._posts[post.id] = post

    def find_by_id(self, post_id: str) -> Post | None:
        return self._posts.get(post_id)

    def delete(self, post_id: str) -> None:
        self._posts.pop(post_id, None)

    def find_latest(self, limit: int = 20) -> list[Post]:
        non_replies = [p for p in self._posts.values() if p.replies_to is None]
        sorted_posts = sorted(non_replies, key=lambda p: p.id, reverse=True)
        return sorted_posts[:limit]

    def find_replies(self, post_id: str) -> list[Post]:
        return [
            post
            for post in self._posts.values()
            if post.replies_to is not None and post.replies_to.id == post_id
        ]
