from fastapi import FastAPI
from app.db.dynamodb import create_table_if_not_exists
from app.Routers import User_router as user_router, auth_router

app = FastAPI(title="FastAPI DynamoDB CRUD with LocalStack")

# Create DynamoDB table if not present
create_table_if_not_exists()

# Include user router
app.include_router(user_router.router)
app.include_router(auth_router.router)
@app.get("/")
def root():
    return {"message": "Welcome to FastAPI + DynamoDB + LocalStack!"}
