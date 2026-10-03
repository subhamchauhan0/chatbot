from pydantic import BaseModel, Field


class chat(BaseModel):
    prompt: str = Field(description='prompt for ai model')
    thread_id: int = Field(description='this is the thread_id for persistence')

