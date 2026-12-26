from sqlmodel import Session, select
from engine import get_session
from backend.src.model.model import UserData
from model.model import UserData, User
session = get_session()

def create_user (user: User):
    user_store = UserData(
        email= user.email,
        username= user.username,
        password=user.password,
        is_active=True
    )

    session.add(user_store)
    session.commit()
    session.refresh(user_store)
    return user_store


def get_user(email: str):
   statement = select(UserData).where(UserData.email == email)
   return session.exec(statement).first()

