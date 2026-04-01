from datetime import datetime

from pydantic import BaseModel, HttpUrl


class DocumentResponse(BaseModel):
    id: int
    title: str
    source_type: str
    source_value: str | None = None
    mime_type: str | None = None
    ocr_used: bool
    extraction_method: str | None = None
    page_count: int
    status: str
    error_message: str | None = None
    task_id: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class UrlImportRequest(BaseModel):
    url: HttpUrl
    title: str | None = None
