from pydantic import BaseModel, EmailStr, field_validator, Field
from typing import Optional

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    sub: Optional[str] = None

class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=72)

    @field_validator("password")
    def validate_password(cls, value):
        if len(value) > 72:
            raise ValueError("Password must not exceed 72 characters")
        return value.strip()

class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=72)

    @field_validator("password")
    def validate_password(cls, value):
        if len(value) > 72:
            raise ValueError("Password must not exceed 72 characters")
        return value.strip()