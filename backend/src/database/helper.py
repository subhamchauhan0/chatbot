from sqlmodel import Session, select
from .engine import engine
from ..model.model import UserData, User


def create_user (user: User):
    user_store = UserData(
        email= user.email,
        username= user.username,
        password=user.password,
        is_active=True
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

