from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class DocumentResponse(BaseModel):
    id: str
    filename: str
    original_filename: str
    file_size: int
    mime_type: str
    content_type: str
    status: str
    page_count: Optional[int] = None
    processing_time_ms: Optional[int] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DocumentListResponse(BaseModel):
    items: List[DocumentResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class UploadResponse(BaseModel):
    id: str
    filename: str
    status: str
    message: str = "File uploaded successfully"


class ExtractResponse(BaseModel):
    id: str
    filename: str
    extracted_text: str
    page_count: Optional[int] = None
    processing_time_ms: int
