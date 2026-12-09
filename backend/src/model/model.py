from pydantic import BaseModel, Field


class chat(BaseModel):
    prompt: str = Field(description='prompt for ai model')
    thread_id: str = Field(description='UUID thread_id for persistence')

