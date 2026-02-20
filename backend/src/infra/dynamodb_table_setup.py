from botocore.exceptions import ClientError

USER_TABLE_NAME = "UserT"
POST_TABLE_NAME = "PostT"


def create_tables(dynamodb_resource) -> None:
    _create_user_table(dynamodb_resource)
    _create_post_table(dynamodb_resource)


def _create_user_table(dynamodb_resource) -> None:
    _safe_create(
        dynamodb_resource,
        TableName=USER_TABLE_NAME,
        KeySchema=[
            {"AttributeName": "pk", "KeyType": "HASH"},
            {"AttributeName": "sk", "KeyType": "RANGE"},
        ],
        AttributeDefinitions=[
            {"AttributeName": "pk", "AttributeType": "S"},
            {"AttributeName": "sk", "AttributeType": "S"},
            {"AttributeName": "username", "AttributeType": "S"},
        ],
        GlobalSecondaryIndexes=[
            {
                "IndexName": "UsernameIndex",
                "KeySchema": [
                    {"AttributeName": "username", "KeyType": "HASH"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            },
        ],
        BillingMode="PAY_PER_REQUEST",
    )


def _create_post_table(dynamodb_resource) -> None:
    _safe_create(
        dynamodb_resource,
        TableName=POST_TABLE_NAME,
        KeySchema=[
            {"AttributeName": "pk", "KeyType": "HASH"},
            {"AttributeName": "sk", "KeyType": "RANGE"},
        ],
        AttributeDefinitions=[
            {"AttributeName": "pk", "AttributeType": "S"},
            {"AttributeName": "sk", "AttributeType": "S"},
            {"AttributeName": "post_type", "AttributeType": "S"},
            {"AttributeName": "replies_to_id", "AttributeType": "S"},
        ],
        GlobalSecondaryIndexes=[
            {
                "IndexName": "LatestPostsIndex",
                "KeySchema": [
                    {"AttributeName": "post_type", "KeyType": "HASH"},
                    {"AttributeName": "pk", "KeyType": "RANGE"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            },
            {
                "IndexName": "RepliesIndex",
                "KeySchema": [
                    {"AttributeName": "replies_to_id", "KeyType": "HASH"},
                    {"AttributeName": "pk", "KeyType": "RANGE"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            },
        ],
        BillingMode="PAY_PER_REQUEST",
    )


def delete_all_tables(dynamodb_resource) -> None:
    for name in (USER_TABLE_NAME, POST_TABLE_NAME):
        try:
            table = dynamodb_resource.Table(name)
            table.delete()
            table.wait_until_not_exists()
        except ClientError:
            pass


def _safe_create(dynamodb_resource, **kwargs) -> None:
    try:
        table = dynamodb_resource.create_table(**kwargs)
        table.wait_until_exists()
    except ClientError as e:
        if e.response["Error"]["Code"] != "ResourceInUseException":
            raise
