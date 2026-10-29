from fastapi import FastAPI, UploadFile, File
from fastapi.responses import StreamingResponse
from .chatbot_simple import getRes
from .model.model import chat
from .chatbot_simple import getChatBackend
from .chatbot_simple import reterive_allThread
from fastapi.middleware.cors import CORSMiddleware

origins = [
    'http://localhost:5173'
]
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Authorization"], # Explicit headers allowed
    max_age=3600,
)

@app.get("/")
def stFunction():
    return {"message":'this is fast api'}

@app.post("/chat/", status_code=201)
def sendChat(prompt : chat):
    return StreamingResponse(
        getRes(prompt),
        media_type="application/x-ndjson",
    )

# we need to have some auth checking system so that if the so user change the code it should not show that user data

@app.get('/getChat/') 
def getChat(id: str, page: int):
    data = getChatBackend(id, page)
    chats = data['chat']
    messages = []
    for ch in chats:
        role = 'user' if ch.type == 'human' else 'assistant'
        messages.append({
            "role": role,
            "content": ch.content,
        })
    return messages


@app.get('/getThread')
def getAllThread():
    return reterive_allThread()

@app.post('/document-upload')
async def uploadDoucument(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf", ".docs", ".docx", ".txt", ".md"):
        return {"error": "Invalid file format"}

    contents =  await file.read()

    print (contents)