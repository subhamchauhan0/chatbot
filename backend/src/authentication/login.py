from datetime import UTC, datetime, timedelta
import jwt
from pwdlib import PasswordHash
from jwt.exceptions import InvalidTokenError
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from .model import User

# use hasher is Argon2
password_hash = PasswordHash.recommended()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


# verify password 
def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)

#  converte to hash using Argon2 hash and using salt to incease randomness

def get_password_hash(password, salt):
    return password_hash.hash(password, salt=salt)


def get_and_check_user(email: str): 
    # some code

    return None


def login (user: User):

    email = user.email
    password =  user.password

    res = get_and_check_user(email)

    if res.error != None:
        return {
            "error": res.error
        }    
    hashed_password = res.hashed_password
    if verify_password(password, hashed_password):

    

    