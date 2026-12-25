from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from ..agent.graph import (
    get_chat_history,
    retrieve_all_threads,
    stream_chat_response,
)
from ..schemas.chat import ChatRequest


router = APIRouter(tags=["chat"])


@router.post("/chat/", status_code=201)
def send_chat(prompt: ChatRequest):
    # for sending streaming response 
    return StreamingResponse(
        stream_chat_response(prompt),
        media_type="application/x-ndjson",
        headers={"X-Accel-Buffering": "no", "Cache-Control": "no-cache"},
    )


# we need to have some auth checking system so that if the user changes the code it should not show that user data
@router.get("/getChat/")
async def get_chat(id: str, page: int = 1):
    return await get_chat_history(id, page)


@router.get("/getThread")
async def get_all_threads():
    return await retrieve_all_threads()
