"""
Integration tests that run against a real MySQL instance.

Requirements:
  - MySQL running via: docker compose up -d
  - Default credentials: post_app_user / post_app_pass on port 3307
  - Database: post_app with schema from docker/mysql/init.sql

Tests are automatically skipped when MySQL is not reachable.
"""

import pytest

from mysql.connector import connect as mysql_connect, Error as MySQLError

from app.exceptions.post_not_found_error import PostNotFoundError
from app.exceptions.unauthorized_error import UnauthorizedError
from app.request.create_post_request import CreatePostRequest
from app.request.delete_post_request import DeletePostRequest
from app.request.quote_post_request import QuotePostRequest
from app.request.registration_request import RegistrationRequest
from app.request.reply_post_request import ReplyPostRequest
from app.service.auth_service import AuthService
from app.service.post_app_service import PostAppService
from infra.mysql_accounts_repository import MysqlAccountsRepository
from infra.mysql_connection import create_mysql_pool
from infra.mysql_post_repository import MysqlPostRepository
from infra.mysql_user_repository import MysqlUserRepository

MYSQL_CONFIG = {
    "host": "localhost",
    "port": 3307,
    "user": "post_app_user",
    "password": "post_app_pass",
    "database": "post_app",
}

TEST_SECRET_KEY = "test-secret-key-for-integration-tests"


def _mysql_is_available() -> bool:
    try:
        conn = mysql_connect(**MYSQL_CONFIG)
        conn.close()
        return True
    except MySQLError:
        return False


pytestmark = pytest.mark.skipif(
    not _mysql_is_available(),
    reason="MySQL not available – start it with: docker compose up -d",
)


@pytest.fixture(autouse=True)
def _clean_tables():
    """Truncate all tables before each test to guarantee isolation."""
    yield
    conn = mysql_connect(**MYSQL_CONFIG)
    cursor = conn.cursor()
    cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
    for table in ("post", "account", "`like`", "`user`"):
        cursor.execute(f"TRUNCATE TABLE {table}")
    cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
    conn.commit()
    conn.close()


@pytest.fixture
def pool():
    return create_mysql_pool(**MYSQL_CONFIG)


@pytest.fixture
def accounts_repo(pool):
    return MysqlAccountsRepository(pool)


@pytest.fixture
def user_repo(pool):
    return MysqlUserRepository(pool)


@pytest.fixture
def post_repo(pool):
    return MysqlPostRepository(pool)


@pytest.fixture
def auth_service(accounts_repo, user_repo):
    return AuthService(accounts_repo, user_repo, TEST_SECRET_KEY)


@pytest.fixture
def post_service(post_repo, accounts_repo, user_repo):
    return PostAppService(post_repo, accounts_repo, user_repo, TEST_SECRET_KEY)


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


class TestMysqlAccountsRepository:
    def test_save_and_find_by_email(self, auth_service, accounts_repo):
        _register_and_login(auth_service)

        account = accounts_repo.find_by_email("user@test.com")
        assert account is not None
        assert str(account.email) == "user@test.com"
        assert account.user.username == "userTest"

    def test_find_by_email_returns_none_when_not_found(self, accounts_repo):
        assert accounts_repo.find_by_email("nobody@test.com") is None

    def test_password_verification_works_after_persistence(
        self, auth_service, accounts_repo
    ):
        _register_and_login(auth_service)

        account = accounts_repo.find_by_email("user@test.com")
        assert account.validate_credentials("user@test.com", "H4ckM3XS097**")
        assert not account.validate_credentials("user@test.com", "wrong")


class TestMysqlUserRepository:
    def test_save_and_find_by_username(self, auth_service, user_repo):
        _register_and_login(auth_service)

        user = user_repo.find_by_username("userTest")
        assert user is not None
        assert user.name == "John"
        assert user.surname == "Doe"
        assert user.country == "USA"

    def test_find_by_username_returns_none_when_not_found(self, user_repo):
        assert user_repo.find_by_username("ghost") is None


class TestMysqlPostRepository:
    def test_create_and_find_post(self, auth_service, post_service):
        token = _register_and_login(auth_service)

        created = post_service.create_post(
            CreatePostRequest(token=token, content="Hello MySQL")
        )

        detail = post_service.get_post_detail(created["id"])
        assert detail["content"] == "Hello MySQL"
        assert detail["author"] == "userTest"

    def test_delete_post(self, auth_service, post_service):
        token = _register_and_login(auth_service)

        created = post_service.create_post(
            CreatePostRequest(token=token, content="To be deleted")
        )
        post_service.delete_post(DeletePostRequest(token=token, post_id=created["id"]))

        with pytest.raises(PostNotFoundError):
            post_service.get_post_detail(created["id"])

    def test_delete_other_users_post_raises_unauthorized(
        self, auth_service, post_service
    ):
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

    def test_reply_stores_reference(self, auth_service, post_service):
        token_x = _register_and_login(
            auth_service, email="x@test.com", username="userX"
        )
        token_y = _register_and_login(
            auth_service, email="y@test.com", username="userY"
        )

        original = post_service.create_post(
            CreatePostRequest(token=token_x, content="I like turtles")
        )
        reply = post_service.reply_post(
            ReplyPostRequest(
                token=token_y, content="Me too!", replies_to=original["id"]
            )
        )

        detail = post_service.get_post_detail(reply["id"])
        assert detail["replies_to"] == original["id"]

    def test_quote_stores_reference(self, auth_service, post_service):
        token_x = _register_and_login(
            auth_service, email="x@test.com", username="userX"
        )
        token_y = _register_and_login(
            auth_service, email="y@test.com", username="userY"
        )

        original = post_service.create_post(
            CreatePostRequest(token=token_x, content="Hot take")
        )
        quote = post_service.quote_post(
            QuotePostRequest(
                token=token_y, content="Interesting", quotes=original["id"]
            )
        )

        detail = post_service.get_post_detail(quote["id"])
        assert detail["quotes"] == original["id"]

    def test_post_detail_includes_replies(self, auth_service, post_service):
        token_x = _register_and_login(
            auth_service, email="x@test.com", username="userX"
        )
        token_y = _register_and_login(
            auth_service, email="y@test.com", username="userY"
        )

        original = post_service.create_post(
            CreatePostRequest(token=token_x, content="Discussion starter")
        )
        r1 = post_service.reply_post(
            ReplyPostRequest(
                token=token_y, content="Reply 1", replies_to=original["id"]
            )
        )
        r2 = post_service.reply_post(
            ReplyPostRequest(
                token=token_x, content="Reply 2", replies_to=original["id"]
            )
        )

        detail = post_service.get_post_detail(original["id"])
        assert len(detail["replies"]) == 2
        reply_ids = {r["id"] for r in detail["replies"]}
        assert r1["id"] in reply_ids
        assert r2["id"] in reply_ids


class TestMysqlFindLatest:
    def test_returns_posts_newest_first(self, auth_service, post_service):
        token = _register_and_login(auth_service)

        post_service.create_post(CreatePostRequest(token=token, content="First"))
        post_service.create_post(CreatePostRequest(token=token, content="Second"))
        post_service.create_post(CreatePostRequest(token=token, content="Third"))

        response = post_service.get_latest_posts()
        posts = response["posts"]
        assert len(posts) == 3
        assert posts[0]["content"] == "Third"
        assert posts[1]["content"] == "Second"
        assert posts[2]["content"] == "First"

    def test_respects_limit(self, auth_service, post_service):
        token = _register_and_login(auth_service)

        for i in range(5):
            post_service.create_post(
                CreatePostRequest(token=token, content=f"Post {i}")
            )

        response = post_service.get_latest_posts(limit=2)
        assert len(response["posts"]) == 2

    def test_returns_empty_list_when_no_posts(self, post_service):
        response = post_service.get_latest_posts()
        assert response["posts"] == []

    def test_excludes_replies_from_latest(self, auth_service, post_service):
        token = _register_and_login(auth_service)

        original = post_service.create_post(
            CreatePostRequest(token=token, content="Original post")
        )
        post_service.reply_post(
            ReplyPostRequest(
                token=token, content="This is a reply", replies_to=original["id"]
            )
        )

        response = post_service.get_latest_posts()
        posts = response["posts"]
        assert len(posts) == 1
        assert posts[0]["content"] == "Original post"

    def test_includes_quoted_posts_in_latest(self, auth_service, post_service):
        token_x = _register_and_login(
            auth_service, email="x@test.com", username="userX"
        )
        token_y = _register_and_login(
            auth_service, email="y@test.com", username="userY"
        )

        original = post_service.create_post(
            CreatePostRequest(token=token_x, content="Original")
        )
        post_service.quote_post(
            QuotePostRequest(
                token=token_y, content="Quoting this", quotes=original["id"]
            )
        )

        response = post_service.get_latest_posts()
        posts = response["posts"]
        assert len(posts) == 2
        contents = [p["content"] for p in posts]
        assert "Quoting this" in contents
        assert "Original" in contents
