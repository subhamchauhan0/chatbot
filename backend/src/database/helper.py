from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlmodel import Session, select

from .engine import engine
from ..model.model import User, UserData, UserThread


def _format_title(title: str | None) -> str:
    if not title:
        return "New conversation"
    normalized = " ".join(title.split())
    if not normalized:
        return "New conversation"
    return normalized[:42] + ("..." if len(normalized) > 42 else "")


def create_user(user: User):
    user_store = UserData(
        email=user.email,
        username=user.username,
        password=user.password,
        is_active=True,
    )

    with Session(engine) as session:
        session.add(user_store)
        session.commit()
        session.refresh(user_store)
        return user_store


def get_user(email: str):
    statement = select(UserData).where(UserData.email == email)
    with Session(engine) as session:
        return session.exec(statement).first()


def check_thread_owner(thread_id: str, user_email: str, title: str | None = None):
    statement = select(UserThread).where(UserThread.thread_id == thread_id)
    with Session(engine) as session:
        res = session.exec(statement).first()
        if not res:
            thread_data = UserThread(
                thread_id=thread_id,
                user_email=user_email,
                title=_format_title(title),
            )
            session.add(thread_data)
            session.commit()
            session.refresh(thread_data)
            return thread_data

        if res.user_email != user_email:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="forbidden",
                headers={"WWW-Authenticate": "Bearer"},
            )

        res.updated_at = datetime.now(timezone.utc)
        if title and res.title == "New conversation":
            res.title = _format_title(title)
        session.add(res)
        session.commit()
        session.refresh(res)
        return res


def get_thread_owner(thread_id: str, user_email: str):
    statement = select(UserThread).where(UserThread.thread_id == thread_id)
    with Session(engine) as session:
        res = session.exec(statement).first()
        if not res:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Thread not found",
            )
        if res.user_email != user_email:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="forbidden",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return res


def get_user_thread(email: str):
    statement = (
        select(UserThread)
        .where(UserThread.user_email == email)
        .order_by(UserThread.updated_at.desc())
    )
    with Session(engine) as session:
        return session.exec(statement).all()


def delete_user_thread(thread_id: str, email_id: str):
    statement = select(UserThread).where(UserThread.thread_id == thread_id)
    with Session(engine) as session:
        res = session.exec(statement).first()
        if not res:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Thread not found",
            )
        if res.user_email != email_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="forbidden",
                headers={"WWW-Authenticate": "Bearer"},
            )
        session.delete(res)
        session.commit()

        session.delete(res)
        session.commit()