import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.routes.auth_routes import create_auth_routes
from app.routes.post_routes import create_post_routes
from app.service.auth_service import AuthService
from app.service.post_app_service import PostAppService
from infra.in_memory_accounts_repository import InMemoryAccountsRepository
from infra.in_memory_post_repository import InMemoryPostRepository
from infra.in_memory_user_repository import InMemoryUserRepository

TEST_SECRET_KEY = "test-secret-key-for-unit-tests-only"


@pytest.fixture
def client() -> TestClient:
    accounts_repo = InMemoryAccountsRepository()
    user_repo = InMemoryUserRepository()
    post_repo = InMemoryPostRepository()

    auth_service = AuthService(accounts_repo, user_repo, TEST_SECRET_KEY)
    post_service = PostAppService(post_repo, accounts_repo, user_repo, TEST_SECRET_KEY)

    test_app = FastAPI()
    test_app.include_router(create_auth_routes(auth_service))
    test_app.include_router(create_post_routes(post_service))

    return TestClient(test_app)


def _register_and_login(
    client: TestClient,
    *,
    email: str = "user@test.com",
    username: str = "userTest",
) -> str:
    client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "H4ckM3XS097**",
            "username": username,
            "name": "John",
            "surname": "Doe",
            "country": "USA",
        },
    )
    response = client.post(
        "/auth/login", json={"email": email, "password": "H4ckM3XS097**"}
    )
    return response.json()["token"]


def _auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


class TestPostCreationAPI:
    """Scenario 1: Post Creation."""

    def test_create_post_returns_201(self, client: TestClient):
        token = _register_and_login(client)

        response = client.post(
            "/posts",
            json={"content": "Hello World"},
            headers=_auth_header(token),
        )

        assert response.status_code == 201
        body = response.json()
        assert body["content"] == "Hello World"
        assert body["author"] == "userTest"
        assert len(body["id"]) == 26

    def test_create_post_without_auth_returns_401(self, client: TestClient):
        response = client.post("/posts", json={"content": "Hello World"})

        assert response.status_code == 401

    def test_create_post_with_empty_content_returns_400(self, client: TestClient):
        token = _register_and_login(client)

        response = client.post(
            "/posts",
            json={"content": ""},
            headers=_auth_header(token),
        )

        assert response.status_code == 400


class TestPostDeletionAPI:
    """Scenario 2: Post Deletion."""

    def test_delete_post_returns_200(self, client: TestClient):
        token = _register_and_login(client)

        created = client.post(
            "/posts",
            json={"content": "Bye world"},
            headers=_auth_header(token),
        )
        post_id = created.json()["id"]

        response = client.delete(f"/posts/{post_id}", headers=_auth_header(token))

        assert response.status_code == 200
        assert response.json()["message"] == "Post deleted successfully"

    def test_delete_nonexistent_post_returns_404(self, client: TestClient):
        token = _register_and_login(client)

        response = client.delete("/posts/nonexistent", headers=_auth_header(token))

        assert response.status_code == 404

    def test_delete_other_users_post_returns_401(self, client: TestClient):
        token_x = _register_and_login(client, email="x@test.com", username="userX")
        token_y = _register_and_login(client, email="y@test.com", username="userY")

        created = client.post(
            "/posts",
            json={"content": "My post"},
            headers=_auth_header(token_x),
        )
        post_id = created.json()["id"]

        response = client.delete(f"/posts/{post_id}", headers=_auth_header(token_y))

        assert response.status_code == 401


class TestPostReplyAPI:
    """Scenario 3: Post Reply."""

    def test_reply_post_returns_201_with_reference(self, client: TestClient):
        token_x = _register_and_login(client, email="x@test.com", username="userX")
        token_y = _register_and_login(client, email="y@test.com", username="userY")

        x_1 = client.post(
            "/posts",
            json={"content": "I like turtles"},
            headers=_auth_header(token_x),
        )
        x_1_id = x_1.json()["id"]

        response = client.post(
            f"/posts/{x_1_id}/reply",
            json={"content": "I like turtles too"},
            headers=_auth_header(token_y),
        )

        assert response.status_code == 201
        body = response.json()
        assert body["content"] == "I like turtles too"
        assert body["author"] == "userY"

    def test_reply_to_nonexistent_post_returns_404(self, client: TestClient):
        token = _register_and_login(client)

        response = client.post(
            "/posts/nonexistent/reply",
            json={"content": "Reply"},
            headers=_auth_header(token),
        )

        assert response.status_code == 404

    def test_reply_without_auth_returns_401(self, client: TestClient):
        response = client.post("/posts/someid/reply", json={"content": "Reply"})

        assert response.status_code == 401


class TestPostQuoteAPI:
    """Scenario 4: Post Quote."""

    def test_quote_post_returns_201_with_reference(self, client: TestClient):
        token_x = _register_and_login(client, email="x@test.com", username="userX")
        token_y = _register_and_login(client, email="y@test.com", username="userY")

        x_1 = client.post(
            "/posts",
            json={"content": "I don't like apples"},
            headers=_auth_header(token_x),
        )
        x_1_id = x_1.json()["id"]

        response = client.post(
            f"/posts/{x_1_id}/quote",
            json={"content": "You are missing lot of fun"},
            headers=_auth_header(token_y),
        )

        assert response.status_code == 201
        body = response.json()
        assert body["content"] == "You are missing lot of fun"
        assert body["author"] == "userY"

    def test_quote_nonexistent_post_returns_404(self, client: TestClient):
        token = _register_and_login(client)

        response = client.post(
            "/posts/nonexistent/quote",
            json={"content": "Quote"},
            headers=_auth_header(token),
        )

        assert response.status_code == 404

    def test_quote_without_auth_returns_401(self, client: TestClient):
        response = client.post("/posts/someid/quote", json={"content": "Quote"})

        assert response.status_code == 401


class TestGetLatestPostsAPI:
    def test_returns_posts_newest_first(self, client: TestClient):
        token = _register_and_login(client)

        client.post("/posts", json={"content": "First"}, headers=_auth_header(token))
        client.post("/posts", json={"content": "Second"}, headers=_auth_header(token))
        client.post("/posts", json={"content": "Third"}, headers=_auth_header(token))

        response = client.get("/posts")

        assert response.status_code == 200
        posts = response.json()["posts"]
        assert len(posts) == 3
        assert posts[0]["content"] == "Third"
        assert posts[1]["content"] == "Second"
        assert posts[2]["content"] == "First"

    def test_respects_limit_query_param(self, client: TestClient):
        token = _register_and_login(client)

        for i in range(5):
            client.post(
                "/posts", json={"content": f"Post {i}"}, headers=_auth_header(token)
            )

        response = client.get("/posts", params={"limit": 2})

        assert response.status_code == 200
        assert len(response.json()["posts"]) == 2

    def test_returns_empty_list_when_no_posts(self, client: TestClient):
        response = client.get("/posts")

        assert response.status_code == 200
        assert response.json()["posts"] == []

    def test_does_not_require_authentication(self, client: TestClient):
        response = client.get("/posts")

        assert response.status_code == 200


class TestGetPostDetailAPI:
    def test_returns_detail_with_replies(self, client: TestClient):
        token_x = _register_and_login(client, email="x@test.com", username="userX")
        token_y = _register_and_login(client, email="y@test.com", username="userY")

        created = client.post(
            "/posts",
            json={"content": "I like turtles"},
            headers=_auth_header(token_x),
        )
        post_id = created.json()["id"]

        r1 = client.post(
            f"/posts/{post_id}/reply",
            json={"content": "Reply 1"},
            headers=_auth_header(token_y),
        )
        r2 = client.post(
            f"/posts/{post_id}/reply",
            json={"content": "Reply 2"},
            headers=_auth_header(token_y),
        )

        response = client.get(f"/posts/{post_id}")

        assert response.status_code == 200
        body = response.json()
        assert body["id"] == post_id
        assert body["content"] == "I like turtles"
        assert body["author"] == "userX"
        assert body["replies_to"] is None
        assert body["quotes"] is None
        assert body["like_count"] == 0
        assert len(body["replies"]) == 2
        reply_ids = {r["id"] for r in body["replies"]}
        assert r1.json()["id"] in reply_ids
        assert r2.json()["id"] in reply_ids

    def test_detail_shows_replies_to_reference(self, client: TestClient):
        token = _register_and_login(client)

        original = client.post(
            "/posts", json={"content": "Original"}, headers=_auth_header(token)
        )
        original_id = original.json()["id"]

        reply = client.post(
            f"/posts/{original_id}/reply",
            json={"content": "Reply"},
            headers=_auth_header(token),
        )
        reply_id = reply.json()["id"]

        response = client.get(f"/posts/{reply_id}")

        assert response.status_code == 200
        assert response.json()["replies_to"] == original_id

    def test_detail_shows_quotes_reference(self, client: TestClient):
        token = _register_and_login(client)

        original = client.post(
            "/posts", json={"content": "Original"}, headers=_auth_header(token)
        )
        original_id = original.json()["id"]

        quote = client.post(
            f"/posts/{original_id}/quote",
            json={"content": "Quoting"},
            headers=_auth_header(token),
        )
        quote_id = quote.json()["id"]

        response = client.get(f"/posts/{quote_id}")

        assert response.status_code == 200
        assert response.json()["quotes"] == original_id

    def test_nonexistent_post_returns_404(self, client: TestClient):
        response = client.get("/posts/nonexistent")

        assert response.status_code == 404

    def test_does_not_require_authentication(self, client: TestClient):
        token = _register_and_login(client)

        created = client.post(
            "/posts", json={"content": "Public"}, headers=_auth_header(token)
        )
        post_id = created.json()["id"]

        response = client.get(f"/posts/{post_id}")

        assert response.status_code == 200
