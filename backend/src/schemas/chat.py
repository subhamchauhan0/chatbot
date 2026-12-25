from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    prompt: str = Field(description="Prompt for AI model")
    thread_id: str = Field(description="UUID thread_id for persistence")


class MessageItem(BaseModel):
    role: str
    content: str


class ThreadMetadata(BaseModel):
    filename: str
    filesize: int
    chunksize: int


class UploadResponse(BaseModel):
    thread_id: str
    thread_metadata: ThreadMetadata


class ThreadSummary(BaseModel):
    thread_id: str
    title: str
