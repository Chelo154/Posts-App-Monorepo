import boto3


def create_dynamodb_resource(*, endpoint_url: str, region_name: str = "us-east-1"):
    return boto3.resource(
        "dynamodb",
        endpoint_url=endpoint_url,
        region_name=region_name,
        aws_access_key_id="test",
        aws_secret_access_key="test",
    )
