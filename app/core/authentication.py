from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import jwt, JWTError
from passlib.context import CryptContext
from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password:str) -> str:
    if not isinstance(password, str):
        password = str(password)

    password = password.strip()
    if len(password.encode('utf-8')) > 72:
        raise ValueError("Password must not exceed 72 bytes")
    return pwd_context.hash(password)

def verify_password(password:str, hashed_password:str) -> bool:
    return pwd_context.verify(password, hashed_password)

def create_access_token(subject:str, expiry_time:Optional[timedelta]=None) -> str:
    cur_time = datetime.now(timezone.utc)
    access_expiry = cur_time + (expiry_time or timedelta(minutes=int(settings.jwt_access_token_expire_minutes)))
    refresh_expiry = cur_time + timedelta(days=int(settings.jwt_refresh_token_expire_days))

    access_key = {
        "sub" : str(subject),
        "exp" : int(access_expiry.timestamp()),
        "iat" : int(cur_time.timestamp()),
        "type": "access"
    }

    refresh_key = {
        "sub" : str(subject),
        "exp" : int(refresh_expiry.timestamp()),
        "iat" : int(cur_time.timestamp()),
        "type": "refresh"
    }

    access_token = jwt.encode(access_key,settings.secret_key, algorithm=settings.algorithm)
    refresh_token = jwt.encode(refresh_key,settings.secret_key, algorithm=settings.algorithm)

    return access_token, refresh_token

def decode_token(token_to_decode: str) -> str:
    return jwt.decode(token_to_decode, settings.secret_key, algorithms=[settings.algorithm])


def verify_token(token_to_verify: str, token_type: str) -> str:
    try:
        payload = jwt.decode(token_to_verify, settings.secret_key, algorithms=[settings.algorithm])
        if payload.get("type") != token_type:
            raise jwt.JWTError(f"Invalid token type: expected {token_type}")
        return payload
    except JWTError:
        return None
