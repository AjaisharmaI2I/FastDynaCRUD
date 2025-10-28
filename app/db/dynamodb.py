import boto3
from app.core.config import settings

dynamodb = boto3.resource(
    "dynamodb",
    region_name=settings.aws_default_region,
    aws_access_key_id=settings.aws_access_key_id,
    aws_secret_access_key=settings.aws_secret_access_key,
    endpoint_url=settings.localstack_endpoint
)

def get_table():
    return dynamodb.Table(settings.dynamodb_table_name)

def create_table_if_not_exists():
    existing_tables = boto3.client(
        "dynamodb",
        region_name=settings.aws_default_region,
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key,
        endpoint_url=settings.localstack_endpoint
    ).list_tables()["TableNames"]

    if settings.dynamodb_table_name not in existing_tables:
        dynamodb.create_table(
            TableName=settings.dynamodb_table_name,
            KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
            ProvisionedThroughput={"ReadCapacityUnits": 5, "WriteCapacityUnits": 5}
        ).wait_until_exists()

