import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from fastapi import HTTPException
from .model.model import chat
from .chatbot_simple import (
    close_chatbot,
    getChatBackend,
    getRes,
    get_chatbot,
    get_embedding,
    ragFunc,
    reterive_allThread,
)
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from uuid import uuid4

# this create a folder /uploads in backend folder to save the uploaded document 
#  
UPLOAD_DIRECTORY = Path(__file__).resolve().parents[1] / "uploads"
SUPPORTED_UPLOAD_EXTENSIONS = {".pdf", ".doc", ".docx", ".txt", ".md"}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024

@asynccontextmanager
async def lifespan(app: FastAPI):
    await asyncio.to_thread(get_embedding)
    await get_chatbot()
    try:
        yield
    finally:
        await close_chatbot()

origins = [
    'http://localhost:5173'
]
app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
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
async def getChat(id: str, page: int):
    data = await getChatBackend(id, page)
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
async def getAllThread():
    return await reterive_allThread()

@app.post('/document-upload')
async def uploadDoucument(thread_id: str = Form(...), file: UploadFile = File(...)):
    filename = file.filename or ""
    extension = Path(filename).suffix.lower()

    print(file)

    if extension not in SUPPORTED_UPLOAD_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported file format.")
    
    contents = await file.read(MAX_UPLOAD_BYTES + 1)

    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds the 10 MB limit.")

    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    return await ragFunc(file, thread_id, contents)