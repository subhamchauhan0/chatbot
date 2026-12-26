from fastapi import APIRouter
from ..model.model import User
from .login import login as login_user
from .signup import signup as signup_user

login_signup = APIRouter(tags=["login_signup"])

@login_signup.post("/login")
def login(user: User):
    return login_user(user)

@login_signup.post("/signup")
async def signup(user: User):
    return await signup_user(user)