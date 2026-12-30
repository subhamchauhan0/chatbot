from typing import Annotated
from pydantic import EmailStr
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, Session, SQLModel, create_engine, select
from datetime import datetime, timezone
from pydantic import BaseModel
from uuid import UUID, uuid4
class UserData(SQLModel, table = True):
    __tablename__ = "users"
    email: EmailStr = Field(unique=True, primary_key=True, max_length=225, index=True)
    username: str = Field(max_length=225)
    password: str = Field(max_length=255)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))



# table for refresh token storage
class RefreshToken(SQLModel, table=True):
    __tablename__ = "refresh_tokens"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    # Links to users.email; ondelete="CASCADE" cleans up tokens if a user is deleted
    user_email: EmailStr = Field(
        foreign_key="users.email",
        ondelete="CASCADE",
        index=True,
        max_length=255,
    )
    # Store a SHA-256 hash of the token, never the raw JWT string
    token_hash: str = Field(unique=True, index=True, max_length=64)
    is_revoked: bool = Field(default=False)
    expires_at: datetime
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserThread(SQLModel, table=True):
    __tablename__ = "user_threads"

    thread_id: str = Field(primary_key=True, max_length=255)
    user_email: EmailStr = Field(
        foreign_key="users.email",
        ondelete="CASCADE",
        index=True,
        max_length=255,
    )
    title: str = Field(default="New conversation", max_length=255)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Token(BaseModel): 
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str| None = None

class SendData(BaseModel):
    username: str
    email: str
    
class User(BaseModel):
    username: str
    email: str | None = None
    password: str | None = None

