from pydantic import BaseModel


class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str| None = None

class User(BaseModel):
    username: str
    email: str | None = None
    full_name: str | None = None
    password: str | None = None

#this is how the user is in the db

class UserInDB(BaseModel):
    email: str
    username: str
    password: str
    time: str
    expiry: str