from pydantic import BaseModel


class SummaryRequest(BaseModel):
    mode: str = "short"


class SummaryResponse(BaseModel):
    summary: str
