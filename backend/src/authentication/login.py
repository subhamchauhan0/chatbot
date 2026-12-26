from datetime import UTC, datetime, timedelta
import jwt
from pwdlib import PasswordHash
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from ..model.model import User, Token
from fastapi import HTTPException, status
from dotenv import load_dotenv
import os 
from ..database.helper import get_user
from .security import algo, dummy_hash, secrete_key, verify_password

load_dotenv()


def get_and_check_user(email: str): 
    # some code
    user = get_user(email=email)
    if not user:
        return None

    return user

def create_acess_token(data: dict, expire_delta: timedelta | None = None):
    to_encode = data.copy()

    if expire_delta:
        expire = datetime.now(UTC) + expire_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=15)

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(to_encode, secrete_key, algorithm=algo)

    return encoded_jwt


def authenticate_user(email: str, username: str, plain_password: str) -> User:
    user = get_and_check_user(email=email)
    if not user:
        verify_password(plain_password=plain_password, hashed_password=dummy_hash)
        return False

    if not verify_password(plain_password, user.password):
        return False

    return user

def login (user: User) -> Token:

    email = user.email
    username = user.username
    password =  user.password
    
    user_db = authenticate_user(email, username, password)

    if not user_db:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        ) 

    acess_token_expiry = timedelta(minutes=15)
    acess_token = create_acess_token(
        data={
            "sub": user_db.username,
            "email": user_db.email,
        }, expire_delta = acess_token_expiry
    )

    return Token(access_token=acess_token, token_type="bearer")


    
    