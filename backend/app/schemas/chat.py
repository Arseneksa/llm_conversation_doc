from pydantic import BaseModel


class ChatRequest(BaseModel):
    question: str
    conversation_id: int | None = None


class SourceChunk(BaseModel):
    citation: str
    page: int | None = None
    chunk_index: int
    score: float
    text: str


class ChatResponse(BaseModel):
    conversation_id: int
    answer: str
    sources: list[SourceChunk]
