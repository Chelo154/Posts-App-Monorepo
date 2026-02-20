import jwt

from app.exceptions.post_not_found_error import PostNotFoundError
from app.exceptions.unauthorized_error import UnauthorizedError
from app.interfaces.accounts_repository import AccountsRepository
from app.interfaces.post_repository import PostRepository
from app.interfaces.user_repository import UserRepository
from app.request.create_post_request import CreatePostRequest
from app.request.delete_post_request import DeletePostRequest
from app.request.quote_post_request import QuotePostRequest
from app.request.reply_post_request import ReplyPostRequest
from app.response.create_post_response import CreatePostResponse
from app.response.delete_post_response import DeletePostResponse
from app.response.latest_posts_response import (
    LatestPostItem,
    LatestPostsResponse,
)
from app.response.post_detail_response import PostDetailResponse, ReplyItem
from domain.entities.user import User


class PostAppService:
    def __init__(
        self,
        post_repository: PostRepository,
        accounts_repository: AccountsRepository,
        user_repository: UserRepository,
        secret_key: str,
    ):
        self._post_repository = post_repository
        self._accounts_repository = accounts_repository
        self._user_repository = user_repository
        self._secret_key = secret_key

    def _authenticate(self, token: str) -> User:
        try:
            payload = jwt.decode(token, self._secret_key, algorithms=["HS256"])
        except jwt.PyJWTError:
            raise UnauthorizedError()

        email = payload.get("email")
        if email is None:
            raise UnauthorizedError()

        account = self._accounts_repository.find_by_email(email)
        if account is None:
            raise UnauthorizedError()

        user = self._user_repository.find_by_username(account.user.username)
        if user is None:
            raise UnauthorizedError()

        return user

    def create_post(self, request: CreatePostRequest) -> CreatePostResponse:
        user = self._authenticate(request["token"])
        post = user.post(content=request["content"])
        self._post_repository.save(post)

        return CreatePostResponse(
            id=post.id, content=post.content, author=post.author.username
        )

    def delete_post(self, request: DeletePostRequest) -> DeletePostResponse:
        user = self._authenticate(request["token"])
        post_id = request["post_id"]

        post = self._post_repository.find_by_id(post_id)
        if post is None:
            raise PostNotFoundError(post_id)

        if post.author.username != user.username:
            raise UnauthorizedError()

        self._post_repository.delete(post_id)
        return DeletePostResponse(message="Post deleted successfully")

    def reply_post(self, request: ReplyPostRequest) -> CreatePostResponse:
        user = self._authenticate(request["token"])

        original_post = self._post_repository.find_by_id(request["replies_to"])
        if original_post is None:
            raise PostNotFoundError(request["replies_to"])

        reply = user.post(content=request["content"], replies_to=original_post)
        self._post_repository.save(reply)

        return CreatePostResponse(
            id=reply.id, content=reply.content, author=reply.author.username
        )

    def quote_post(self, request: QuotePostRequest) -> CreatePostResponse:
        user = self._authenticate(request["token"])

        quoted_post = self._post_repository.find_by_id(request["quotes"])
        if quoted_post is None:
            raise PostNotFoundError(request["quotes"])

        post = user.post(content=request["content"], quotes=quoted_post)
        self._post_repository.save(post)

        return CreatePostResponse(
            id=post.id, content=post.content, author=post.author.username
        )

    def get_latest_posts(self, limit: int = 20) -> LatestPostsResponse:
        posts = self._post_repository.find_latest(limit)
        items = [
            LatestPostItem(id=p.id, content=p.content, author=p.author.username)
            for p in posts
        ]
        return LatestPostsResponse(posts=items)

    def get_post_detail(self, post_id: str) -> PostDetailResponse:
        post = self._post_repository.find_by_id(post_id)
        if post is None:
            raise PostNotFoundError(post_id)

        reply_posts = self._post_repository.find_replies(post_id)
        replies = [
            ReplyItem(id=r.id, content=r.content, author=r.author.username)
            for r in reply_posts
        ]

        return PostDetailResponse(
            id=post.id,
            content=post.content,
            author=post.author.username,
            replies_to=post.replies_to.id if post.replies_to else None,
            quotes=post.quotes.id if post.quotes else None,
            replies=replies,
            like_count=0,
        )
