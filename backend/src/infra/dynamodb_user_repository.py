import json

from boto3.dynamodb.conditions import Key

from app.interfaces.user_repository import UserRepository
from domain.entities.user import User
from infra.dynamodb_table_setup import USER_TABLE_NAME


class DynamoDBUserRepository(UserRepository):
    def __init__(self, dynamodb_resource) -> None:
        self._table = dynamodb_resource.Table(USER_TABLE_NAME)

    def save(self, user: User) -> None:
        pass

    def find_by_username(self, username: str) -> User | None:
        response = self._table.query(
            IndexName="UsernameIndex",
            KeyConditionExpression=Key("username").eq(username),
        )
        items = response.get("Items", [])
        if not items:
            return None

        item = items[0]
        data = json.loads(item["data"])
        return User(
            username=username,
            name=data["name"],
            surname=data["surname"],
            country=data["country"],
        )
