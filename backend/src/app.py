from fastapi import FastAPI
from pydantic import BaseModel, Field
from .chatbot import getRes
from .model.model import chat

app = FastAPI()


@app.get("/")
def stFunction():
    return {"message":'this is fast api'}

@app.post("/chat/", status_code=201)
def sendChat(prompt : chat):
    return getRes(prompt)
    