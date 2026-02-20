import json

from boto3.dynamodb.conditions import Key

from app.interfaces.post_repository import PostRepository
from domain.entities.post import Post
from domain.entities.user import User
from infra.dynamodb_table_setup import POST_TABLE_NAME, USER_TABLE_NAME


class DynamoDBPostRepository(PostRepository):
    def __init__(self, dynamodb_resource) -> None:
        self._post_table = dynamodb_resource.Table(POST_TABLE_NAME)
        self._user_table = dynamodb_resource.Table(USER_TABLE_NAME)

    def save(self, post: Post) -> None:
        sk = self._build_sort_key(post)
        post_type = "REPLY" if post.replies_to else "POST"

        item: dict = {
            "pk": post.id,
            "sk": sk,
            "content": post.content,
            "author_username": post.author.username,
            "post_type": post_type,
        }

        if post.replies_to:
            item["replies_to_id"] = post.replies_to.id
        if post.quotes:
            item["quotes_id"] = post.quotes.id

        self._post_table.put_item(Item=item)

    def find_by_id(self, post_id: str) -> Post | None:
        response = self._post_table.query(
            KeyConditionExpression=Key("pk").eq(post_id) & Key("sk").between("o", "s"),
        )
        items = response.get("Items", [])
        if not items:
            return None
        return self._item_to_post(items[0])

    def delete(self, post_id: str) -> None:
        response = self._post_table.query(
            KeyConditionExpression=Key("pk").eq(post_id) & Key("sk").between("o", "s"),
        )
        items = response.get("Items", [])
        if not items:
            return
        item = items[0]
        self._post_table.delete_item(Key={"pk": item["pk"], "sk": item["sk"]})

    def find_latest(self, limit: int = 20) -> list[Post]:
        response = self._post_table.query(
            IndexName="LatestPostsIndex",
            KeyConditionExpression=Key("post_type").eq("POST"),
            ScanIndexForward=False,
            Limit=limit,
        )
        items = response.get("Items", [])
        return [self._item_to_post(item) for item in items]

    def find_replies(self, post_id: str) -> list[Post]:
        response = self._post_table.query(
            IndexName="RepliesIndex",
            KeyConditionExpression=Key("replies_to_id").eq(post_id),
        )
        items = response.get("Items", [])
        return [self._item_to_post(item) for item in items]

    def _item_to_post(self, item: dict) -> Post:
        author = self._load_user(item["author_username"])

        replies_to = None
        if "replies_to_id" in item:
            replies_to = self._load_shallow_post(item["replies_to_id"])

        quotes = None
        if "quotes_id" in item:
            quotes = self._load_shallow_post(item["quotes_id"])

        return Post(
            id=item["pk"],
            content=item["content"],
            author=author,
            replies_to=replies_to,
            quotes=quotes,
        )

    def _load_shallow_post(self, post_id: str) -> Post | None:
        response = self._post_table.query(
            KeyConditionExpression=Key("pk").eq(post_id) & Key("sk").between("o", "s"),
        )
        items = response.get("Items", [])
        if not items:
            return None
        item = items[0]
        author = self._load_user(item["author_username"])
        return Post(
            id=item["pk"],
            content=item["content"],
            author=author,
        )

    def _load_user(self, username: str) -> User:
        response = self._user_table.query(
            IndexName="UsernameIndex",
            KeyConditionExpression=Key("username").eq(username),
        )
        items = response.get("Items", [])
        if not items:
            raise ValueError(f"User '{username}' not found")
        item = items[0]
        data = json.loads(item["data"])
        return User(
            username=username,
            name=data["name"],
            surname=data["surname"],
            country=data["country"],
        )

    @staticmethod
    def _build_sort_key(post: Post) -> str:
        if post.replies_to:
            return f"r#{post.replies_to.id}"
        if post.quotes:
            return f"q#{post.quotes.id}"
        return "p#"
