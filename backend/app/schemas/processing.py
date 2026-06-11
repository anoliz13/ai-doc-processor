from datetime import datetime
from typing import Optional, Any, List
from pydantic import BaseModel, Field


class ProcessRequest(BaseModel):
    document_id: str = Field(..., description="Document ID to process")
    prompt: str = Field(..., description="AI prompt for processing", min_length=1, max_length=5000)
    provider: Optional[str] = Field(None, description="AI provider: openai or anthropic")
    model: Optional[str] = Field(None, description="AI model name")


class ProcessResponse(BaseModel):
    id: str
    document_id: str
    prompt_template: str
    processed_text: str
    provider: str
    model: str
    tokens_used: Optional[int] = None
    processing_time_ms: Optional[int] = None
    created_at: datetime


class BatchProcessRequest(BaseModel):
    document_ids: List[str] = Field(..., description="List of document IDs to process", min_length=1, max_length=50)
    prompt: str = Field(..., description="AI prompt for processing", min_length=1, max_length=5000)
    provider: Optional[str] = None
    model: Optional[str] = None


class BatchProcessResponse(BaseModel):
    task_id: str
    total_documents: int
    status: str = "queued"
    message: str = "Batch processing task queued"


class SearchRequest(BaseModel):
    query: str = Field("", description="Search query")
    start_date: Optional[str] = Field(None, description="Filter by start date (YYYY-MM-DD)")
    end_date: Optional[str] = Field(None, description="Filter by end date (YYYY-MM-DD)")
    status: Optional[str] = Field(None, description="Filter by status")
    page: int = Field(1, ge=1, description="Page number")
    page_size: int = Field(20, ge=1, le=100, description="Items per page")


class SearchResult(BaseModel):
    id: str
    filename: str
    original_filename: str
    content_type: str
    status: str
    extracted_text: Optional[str] = None
    processed_text: Optional[str] = None
    prompt_template: Optional[str] = None
    created_at: datetime
    score: Optional[float] = None


class SearchResponse(BaseModel):
    items: List[SearchResult]
    total: int
    page: int
    page_size: int
    total_pages: int


class ExportRequest(BaseModel):
    format: str = Field("csv", description="Export format: csv or json", pattern="^(csv|json)$")
    document_ids: Optional[List[str]] = Field(None, description="Specific document IDs to export")
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    status: Optional[str] = None
