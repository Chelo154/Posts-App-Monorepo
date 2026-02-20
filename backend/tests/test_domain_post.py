import pytest

from domain.entities.post import Post
from domain.entities.user import User
from domain.exceptions.invalid_post_error import InvalidPostError


def _make_user(username: str = "userTest") -> User:
    return User(username, "John", "Doe", "USA")


class TestPost:
    def test_creates_post_with_auto_generated_ulid(self):
        user = _make_user()
        post = Post(content="Hello World", author=user)

        assert post.id is not None
        assert len(post.id) == 26
        assert post.content == "Hello World"
        assert post.author is user

    def test_creates_post_with_provided_id(self):
        user = _make_user()
        post = Post(content="Hello World", author=user, id="01JTEST1234567890ABCDE")

        assert post.id == "01JTEST1234567890ABCDE"

    def test_raises_on_empty_content(self):
        user = _make_user()

        with pytest.raises(InvalidPostError, match="content cannot be empty"):
            Post(content="", author=user)

    def test_raises_on_whitespace_only_content(self):
        user = _make_user()

        with pytest.raises(InvalidPostError, match="content cannot be empty"):
            Post(content="   ", author=user)

    def test_post_stores_replies_to_reference(self):
        user_x = _make_user("userX")
        user_y = _make_user("userY")

        original = Post(content="I like turtles", author=user_x)
        reply = Post(content="I like turtles too", author=user_y, replies_to=original)

        assert reply.replies_to is original
        assert reply.quotes is None

    def test_post_stores_quotes_reference(self):
        user_x = _make_user("userX")
        user_y = _make_user("userY")

        original = Post(content="I don't like apples", author=user_x)
        quote = Post(
            content="You are missing lot of fun", author=user_y, quotes=original
        )

        assert quote.quotes is original
        assert quote.replies_to is None

    def test_each_post_gets_unique_ulid(self):
        user = _make_user()
        post_a = Post(content="First", author=user)
        post_b = Post(content="Second", author=user)

        assert post_a.id != post_b.id


class TestUserPost:
    def test_user_post_creates_post_with_correct_author(self):
        user = _make_user()
        post = user.post("Hello World")

        assert post.content == "Hello World"
        assert post.author is user
        assert post.replies_to is None
        assert post.quotes is None

    def test_user_post_creates_reply(self):
        user_x = _make_user("userX")
        user_y = _make_user("userY")

        original = user_x.post("I like turtles")
        reply = user_y.post("I like turtles too", replies_to=original)

        assert reply.replies_to is original
        assert reply.author is user_y

    def test_user_post_creates_quote(self):
        user_x = _make_user("userX")
        user_y = _make_user("userY")

        original = user_x.post("I don't like apples")
        quote = user_y.post("You are missing lot of fun", quotes=original)

        assert quote.quotes is original
        assert quote.author is user_y
