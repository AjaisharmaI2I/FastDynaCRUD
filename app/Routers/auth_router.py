from fastapi import APIRouter, HTTPException, Depends, status
from datetime import timedelta
from app.Schemas.auth_schema import Token, UserLogin, UserRegister
from app.core.authentication import hash_password, verify_password, create_access_token, decode_token, verify_token
from app.db.dynamodb import get_table
from app.db.user_repo import get_user_by_email, create_user, get_user_by_id
from app.Models.User import UserModel
from app.core.config import settings
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import JWTError

router = APIRouter(prefix="/auth", tags=["Authentication"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")
table = get_table() 

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(user: UserRegister):
    existing_user = get_user_by_email(user.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = hash_password(user.password)
    user_item = UserModel.create_item(name=user.name, email=user.email, password=hashed_password)
    create_user(user_item)

    safe = {key: val for key, val in user_item.items() if key != "password"}
    return safe


@router.post("/login", response_model=Token)
def login(user: UserLogin):
    response = get_user_by_email(user.email)
    item = response.get("Items", [])
    if not item:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if not verify_password(user.password, item[0]["password"]):
        raise HTTPException(
            status_code=status.HTTP_400_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token_expires = timedelta(minutes=int(settings.jwt_expiration_minutes))
    access_token, refresh_token = create_access_token(subject=item[0]["id"], expiry_time=access_token_expires)
    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}

@router.post("/refresh")
def refresh_token(refresh_token: str):
    payload = verify_token(refresh_token, expected_type="refresh")
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired refresh token")

    user_id = payload.get("sub")
    access_token, new_refresh_token = create_access_token(user_id)
    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }


@router.post("/token", response_model=Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = get_user_by_email(form_data.username)
    if not user or not verify_password(form_data.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token_expires = timedelta(minutes=int(settings.jwt_access_token_expire_minutes))
    access_token, refresh_token = create_access_token(subject=user["id"], expiry_time=access_token_expires)
    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}

def get_current_user(token: str = Depends(oauth2_scheme)):
    cred_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_token(token)
        user_id: str = payload.get("sub")
        if user_id is None:
            raise cred_exception
    except JWTError:
        raise cred_exception
    
    user = get_user_by_id(user_id)
    if user is None:
        raise cred_exception
    
    user.pop("hashed_password", None)
    return user 
    

@router.get("/me")
def read_users_me(current_user: dict = Depends(get_current_user)):
    return current_user