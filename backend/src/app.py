import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .agent.graph import close_chatbot, get_chatbot
from .config import settings
from .routes.chat import router as chat_router
from .routes.documents import router as documents_router
from .services.rag_service import get_embedding
from .authentication.login_route import login_signup
from .database.engine import create_db_table

@asynccontextmanager
async def lifespan(app: FastAPI):
    await asyncio.to_thread(get_embedding)
    await get_chatbot()
    create_db_table()
    try:
        yield
    finally:
        await close_chatbot()


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    max_age=3600,
)


@app.get("/")
def health_check():
    return {"message": "this is fast api"}

app.include_router(login_signup)
app.include_router(chat_router)
app.include_router(documents_router)
