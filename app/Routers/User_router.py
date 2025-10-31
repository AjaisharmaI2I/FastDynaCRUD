from fastapi import APIRouter, HTTPException
from app.db.dynamodb import get_table
from app.Models.User import UserModel
from app.Schemas.User_Schema import UserCreate, UserResponse, UserUpdate
from boto3.dynamodb.conditions import Key

router = APIRouter(prefix="/users", tags=["Users"])

table = get_table()

@router.post("/", response_model=UserResponse)
def create_user(user: UserCreate):
    item = UserModel.create_item(user.name, user.email, user.password)
    table.put_item(Item=item)
    return item

@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: str):
    response = table.get_item(Key={"id": user_id})
    item = response.get("Item")
    if not item:
        raise HTTPException(status_code=404, detail="User not found")

    item.pop("hashed_password", None)
    return item

@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: str, user: UserUpdate):
    response = table.get_item(Key={"id": user_id})
    item = response.get("Item")
    if not item:
        raise HTTPException(status_code=404, detail="User not found")

    updated_item = {**item, **user.dict(exclude_unset=True)}
    table.put_item(Item=updated_item)
    return updated_item

@router.delete("/{user_id}")
def delete_user(user_id: str):
    table.delete_item(Key={"id": user_id})
    return {"message": f"User {user_id} deleted successfully"}

@router.get("/", response_model=list[UserResponse])
def list_users():
    response = table.scan()

    items = response.get("Items", [])

    for item in items:
        item.pop("hashed_password", None)

    return items
