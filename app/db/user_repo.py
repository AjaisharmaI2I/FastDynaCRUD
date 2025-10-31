from typing import Optional
from app.db.dynamodb import get_table
from boto3.dynamodb.conditions import Attr

table = get_table()

def get_user_by_id(user_id: str) -> Optional[dict]:
    response = table.get_item(Key={"id": user_id})
    return response.get("Item")

def get_user_by_email(email: str) -> Optional[dict]:
    response = table.scan(
        FilterExpression=Attr("email").eq(email)
    )
    items = response.get("Items", [])
    return items[0] if items else None

def create_user(item: dict) -> dict:
    table.put_item(Item=item)
    return item

