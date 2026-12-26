from datetime import UTC, datetime, timedelta
from typing import Annotated
import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash
from pydantic import BaseModel
from ..model.model import User, SendData
from .security import get_password_hash
from ..database.helper import create_user

async def signup(data: User):
    if not data:
        raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="not valid input",
                    headers={"WWW-Authenticate": "Bearer"},
                )

    username = data.username
    email = data.email
    password = data.password  

    hash_password = get_password_hash(password)
    data.password = hash_password
    user_db = create_user(data)

    if not user_db:
        raise HTTPException(
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = "Interval Server Error",
            headers={"WWW-Authenticate": "Bearer"}
        )

    send_data = SendData(
        username=user_db.username,
        email = user_db.email
    )

    return send_data        
