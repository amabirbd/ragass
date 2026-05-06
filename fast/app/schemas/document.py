from datetime import datetime
from pydantic import BaseModel
from typing import Optional
from uuid import UUID


class DocumentResponse(BaseModel):
    id: UUID
    filename: str
    content_type: Optional[str]
    status: str
    chunk_count: int
    error: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class SearchRequest(BaseModel):
    query: str
    limit: int = 3


class UrlIngestRequest(BaseModel):
    url: str


class SearchResult(BaseModel):
    document_id: UUID
    chunk_id: Optional[UUID]
    filename: str
    page_number: Optional[int]
    text: str
    score: Optional[str] = None
