import jwt
from pwdlib import PasswordHash
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from ..model.model import User, Token
from fastapi import HTTPException, status
from dotenv import load_dotenv
import os 

load_dotenv()

secrete_key = os.getenv("secrete-key")
# use HS256 it is combine base64 encoding  
algo = os.getenv("algorithm", "HS256")
# use hasher is Argon2
password_hash = PasswordHash.recommended()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

salt = os.getenv("salt")

#it is used when username is wrong the we will compare the entered password with this dummy password
# to introduce latency so that attacker don't know whether it is valid username aur not 
dummy_hash = password_hash.hash("dummy-password")


# verify password 
def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)

#  converte to hash using Argon2 hash and using salt to incease randomness

def get_password_hash(password):
    return password_hash.hash(password)