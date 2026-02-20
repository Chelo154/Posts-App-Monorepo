import json

from boto3.dynamodb.conditions import Key

from app.interfaces.accounts_repository import AccountsRepository
from domain.entities.account import Account
from infra.dynamodb_table_setup import USER_TABLE_NAME


class DynamoDBAccountsRepository(AccountsRepository):
    def __init__(self, dynamodb_resource) -> None:
        self._table = dynamodb_resource.Table(USER_TABLE_NAME)

    def save(self, account: Account) -> None:
        account_data = json.dumps(
            {
                "password": account.password.hashed_value,
                "username": account.user.username,
            }
        )
        user_data = json.dumps(
            {
                "name": account.user.name,
                "surname": account.user.surname,
                "country": account.user.country,
            }
        )

        email = str(account.email)

        with self._table.batch_writer() as batch:
            batch.put_item(
                Item={
                    "pk": email,
                    "sk": "u#account",
                    "data": account_data,
                }
            )
            batch.put_item(
                Item={
                    "pk": email,
                    "sk": "u#user",
                    "username": account.user.username,
                    "data": user_data,
                }
            )

    def find_by_email(self, email: str) -> Account | None:
        response = self._table.query(
            KeyConditionExpression=Key("pk").eq(email),
        )
        items = response.get("Items", [])

        account_item = None
        user_item = None
        for item in items:
            if item["sk"] == "u#account":
                account_item = item
            elif item["sk"] == "u#user":
                user_item = item

        if account_item is None or user_item is None:
            return None

        account_data = json.loads(account_item["data"])
        user_data = json.loads(user_item["data"])

        return Account.from_persistence(
            email=email,
            hashed_password=account_data["password"],
            username=account_data["username"],
            name=user_data["name"],
            surname=user_data["surname"],
            country=user_data["country"],
        )
