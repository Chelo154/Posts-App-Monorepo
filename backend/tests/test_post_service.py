import pytest

from app.exceptions.post_not_found_error import PostNotFoundError
from app.exceptions.unauthorized_error import UnauthorizedError
from app.request.create_post_request import CreatePostRequest
from app.request.delete_post_request import DeletePostRequest
from app.request.quote_post_request import QuotePostRequest
from app.request.registration_request import RegistrationRequest
from app.request.reply_post_request import ReplyPostRequest
from app.service.auth_service import AuthService
from app.service.post_app_service import PostAppService
from infra.in_memory_accounts_repository import InMemoryAccountsRepository
from infra.in_memory_post_repository import InMemoryPostRepository
from infra.in_memory_user_repository import InMemoryUserRepository

TEST_SECRET_KEY = "test-secret-key-for-unit-tests-only"


def _build_services() -> tuple[AuthService, PostAppService, InMemoryPostRepository]:
    accounts_repo = InMemoryAccountsRepository()
    user_repo = InMemoryUserRepository()
    post_repo = InMemoryPostRepository()

    auth_service = AuthService(accounts_repo, user_repo, TEST_SECRET_KEY)
    post_service = PostAppService(post_repo, accounts_repo, user_repo, TEST_SECRET_KEY)

    return auth_service, post_service, post_repo


def _register_and_login(
    auth_service: AuthService,
    *,
    email: str = "user@test.com",
    username: str = "userTest",
) -> str:
    auth_service.register(
        RegistrationRequest(
            email=email,
            password="H4ckM3XS097**",
            username=username,
            name="John",
            surname="Doe",
            country="USA",
        )
    )
    response = auth_service.login({"email": email, "password": "H4ckM3XS097**"})
    return response["token"]


class TestPostCreation:
    """Scenario 1: Post Creation."""

    def test_create_post_returns_post_data(self):
        auth_service, post_service, _ = _build_services()
        token = _register_and_login(auth_service)

        response = post_service.create_post(
            CreatePostRequest(token=token, content="Hello World")
        )

        assert response["content"] == "Hello World"
        assert response["author"] == "userTest"
        assert len(response["id"]) == 26

    def test_created_post_can_be_retrieved(self):
        auth_service, post_service, post_repo = _build_services()
        token = _register_and_login(auth_service)

        response = post_service.create_post(
            CreatePostRequest(token=token, content="Hello World")
        )

        saved_post = post_repo.find_by_id(response["id"])
        assert saved_post is not None
        assert saved_post.content == "Hello World"


class TestPostDeletion:
    """Scenario 2: Post Deletion."""

    def test_delete_post_removes_it(self):
        auth_service, post_service, post_repo = _build_services()
        token = _register_and_login(auth_service)

        created = post_service.create_post(
            CreatePostRequest(token=token, content="Bye world")
        )

        response = post_service.delete_post(
            DeletePostRequest(token=token, post_id=created["id"])
        )

        assert response["message"] == "Post deleted successfully"
        assert post_repo.find_by_id(created["id"]) is None

    def test_delete_nonexistent_post_raises_not_found(self):
        auth_service, post_service, _ = _build_services()
        token = _register_and_login(auth_service)

        with pytest.raises(PostNotFoundError):
            post_service.delete_post(
                DeletePostRequest(token=token, post_id="nonexistent")
            )

    def test_delete_other_users_post_raises_unauthorized(self):
        auth_service, post_service, _ = _build_services()
        token_x = _register_and_login(
            auth_service, email="x@test.com", username="userX"
        )
        token_y = _register_and_login(
            auth_service, email="y@test.com", username="userY"
        )

        created = post_service.create_post(
            CreatePostRequest(token=token_x, content="My post")
        )

        with pytest.raises(UnauthorizedError):
            post_service.delete_post(
                DeletePostRequest(token=token_y, post_id=created["id"])
            )


class TestPostReply:
    """Scenario 3: Post Reply."""

    def test_reply_stores_reference_to_original(self):
        auth_service, post_service, post_repo = _build_services()
        token_x = _register_and_login(
            auth_service, email="x@test.com", username="userX"
        )
        token_y = _register_and_login(
            auth_service, email="y@test.com", username="userY"
        )

        x_1 = post_service.create_post(
            CreatePostRequest(token=token_x, content="I like turtles")
        )

        y_1 = post_service.reply_post(
            ReplyPostRequest(
                token=token_y, content="I like turtles too", replies_to=x_1["id"]
            )
        )

        assert y_1["content"] == "I like turtles too"
        assert y_1["author"] == "userY"

        saved_reply = post_repo.find_by_id(y_1["id"])
        assert saved_reply is not None
        assert saved_reply.replies_to is not None
        assert saved_reply.replies_to.id == x_1["id"]

    def test_reply_to_nonexistent_post_raises_not_found(self):
        auth_service, post_service, _ = _build_services()
        token = _register_and_login(auth_service)

        with pytest.raises(PostNotFoundError):
            post_service.reply_post(
                ReplyPostRequest(token=token, content="Reply", replies_to="nonexistent")
            )


class TestPostQuote:
    """Scenario 4: Post Quote."""

    def test_quote_stores_reference_to_original(self):
        auth_service, post_service, post_repo = _build_services()
        token_x = _register_and_login(
            auth_service, email="x@test.com", username="userX"
        )
        token_y = _register_and_login(
            auth_service, email="y@test.com", username="userY"
        )

        x_1 = post_service.create_post(
            CreatePostRequest(token=token_x, content="I don't like apples")
        )

        y_1 = post_service.quote_post(
            QuotePostRequest(
                token=token_y,
                content="You are missing lot of fun",
                quotes=x_1["id"],
            )
        )

        assert y_1["content"] == "You are missing lot of fun"
        assert y_1["author"] == "userY"

        saved_quote = post_repo.find_by_id(y_1["id"])
        assert saved_quote is not None
        assert saved_quote.quotes is not None
        assert saved_quote.quotes.id == x_1["id"]

    def test_quote_nonexistent_post_raises_not_found(self):
        auth_service, post_service, _ = _build_services()
        token = _register_and_login(auth_service)

        with pytest.raises(PostNotFoundError):
            post_service.quote_post(
                QuotePostRequest(token=token, content="Quote", quotes="nonexistent")
            )


class TestGetLatestPosts:
    def test_returns_posts_newest_first(self):
        auth_service, post_service, _ = _build_services()
        token = _register_and_login(auth_service)

        post_service.create_post(CreatePostRequest(token=token, content="First"))
        post_service.create_post(CreatePostRequest(token=token, content="Second"))
        post_service.create_post(CreatePostRequest(token=token, content="Third"))

        response = post_service.get_latest_posts()

        assert len(response["posts"]) == 3
        assert response["posts"][0]["content"] == "Third"
        assert response["posts"][1]["content"] == "Second"
        assert response["posts"][2]["content"] == "First"

    def test_respects_limit(self):
        auth_service, post_service, _ = _build_services()
        token = _register_and_login(auth_service)

        for i in range(5):
            post_service.create_post(
                CreatePostRequest(token=token, content=f"Post {i}")
            )

        response = post_service.get_latest_posts(limit=2)

        assert len(response["posts"]) == 2

    def test_returns_empty_list_when_no_posts(self):
        _, post_service, _ = _build_services()

        response = post_service.get_latest_posts()

        assert response["posts"] == []

    def test_each_item_has_correct_shape(self):
        auth_service, post_service, _ = _build_services()
        token = _register_and_login(auth_service)

        post_service.create_post(CreatePostRequest(token=token, content="Hello"))

        response = post_service.get_latest_posts()
        item = response["posts"][0]

        assert "id" in item
        assert item["content"] == "Hello"
        assert item["author"] == "userTest"


class TestGetPostDetail:
    def test_returns_detail_for_existing_post(self):
        auth_service, post_service, _ = _build_services()
        token = _register_and_login(auth_service)

        created = post_service.create_post(
            CreatePostRequest(token=token, content="Hello World")
        )

        detail = post_service.get_post_detail(created["id"])

        assert detail["id"] == created["id"]
        assert detail["content"] == "Hello World"
        assert detail["author"] == "userTest"
        assert detail["replies_to"] is None
        assert detail["quotes"] is None
        assert detail["replies"] == []
        assert detail["like_count"] == 0

    def test_replies_contain_actual_reply_posts(self):
        auth_service, post_service, _ = _build_services()
        token_x = _register_and_login(
            auth_service, email="x@test.com", username="userX"
        )
        token_y = _register_and_login(
            auth_service, email="y@test.com", username="userY"
        )

        original = post_service.create_post(
            CreatePostRequest(token=token_x, content="I like turtles")
        )

        reply_1 = post_service.reply_post(
            ReplyPostRequest(
                token=token_y, content="Reply 1", replies_to=original["id"]
            )
        )
        reply_2 = post_service.reply_post(
            ReplyPostRequest(
                token=token_y, content="Reply 2", replies_to=original["id"]
            )
        )

        detail = post_service.get_post_detail(original["id"])

        assert len(detail["replies"]) == 2
        reply_ids = {r["id"] for r in detail["replies"]}
        assert reply_1["id"] in reply_ids
        assert reply_2["id"] in reply_ids
        for reply in detail["replies"]:
            assert reply["author"] == "userY"
            assert "content" in reply

    def test_detail_includes_replies_to_reference(self):
        auth_service, post_service, _ = _build_services()
        token_x = _register_and_login(
            auth_service, email="x@test.com", username="userX"
        )
        token_y = _register_and_login(
            auth_service, email="y@test.com", username="userY"
        )

        original = post_service.create_post(
            CreatePostRequest(token=token_x, content="Original")
        )
        reply = post_service.reply_post(
            ReplyPostRequest(token=token_y, content="Reply", replies_to=original["id"])
        )

        detail = post_service.get_post_detail(reply["id"])

        assert detail["replies_to"] == original["id"]
        assert detail["quotes"] is None

    def test_detail_includes_quotes_reference(self):
        auth_service, post_service, _ = _build_services()
        token_x = _register_and_login(
            auth_service, email="x@test.com", username="userX"
        )
        token_y = _register_and_login(
            auth_service, email="y@test.com", username="userY"
        )

        original = post_service.create_post(
            CreatePostRequest(token=token_x, content="Original")
        )
        quote = post_service.quote_post(
            QuotePostRequest(
                token=token_y, content="Quoting you", quotes=original["id"]
            )
        )

        detail = post_service.get_post_detail(quote["id"])

        assert detail["quotes"] == original["id"]
        assert detail["replies_to"] is None

    def test_nonexistent_post_raises_not_found(self):
        _, post_service, _ = _build_services()

        with pytest.raises(PostNotFoundError):
            post_service.get_post_detail("nonexistent")


class TestPostAuthentication:
    def test_create_post_without_valid_token_raises_unauthorized(self):
        _, post_service, _ = _build_services()

        with pytest.raises(UnauthorizedError):
            post_service.create_post(
                CreatePostRequest(token="invalid-token", content="Hello")
            )

    def test_create_post_with_empty_token_raises_unauthorized(self):
        _, post_service, _ = _build_services()

        with pytest.raises(UnauthorizedError):
            post_service.create_post(CreatePostRequest(token="", content="Hello"))
