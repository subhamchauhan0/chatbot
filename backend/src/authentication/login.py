from datetime import UTC, datetime, timedelta
import jwt
from pwdlib import PasswordHash
from jwt.exceptions import InvalidTokenError
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from .model import User, Token
from dotenv import load_dotenv
from fastapi import HTTPException, status
import os 

load_dotenv()

secrete_key =os.getenv("secrete-key")
# use HS256 it is combine base64 encoding  
algo =  os.getenv("algorithm")
# use hasher is Argon2
password_hash = PasswordHash.recommended()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

#it is used when username is wrong the we will compare the entered password with this dummy password
# to introduce latency so that attacker don't know whether it is valid username aur not 
dummy_hash = password_hash.hash("dummy-password")

# verify password 
def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)

#  converte to hash using Argon2 hash and using salt to incease randomness

def get_password_hash(password, salt):
    return password_hash.hash(password, salt=salt)


def get_and_check_user(email: str): 
    # some code

    return None


def create_acess_token(data: dict, expire_delta: timedelta | None = None):
    to_encode = data.copy()

    if expire_delta:
        expire = datetime.now(UTC) + expire_delta
    else:
        expire = datetime.now(UTC) + expire_delta(minutes=15)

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

    return Token(acess_token= acess_token, token_type="bearer")


    
    