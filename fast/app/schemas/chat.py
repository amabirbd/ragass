from datetime import datetime
from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID


class ConversationCreate(BaseModel):
    title: str = "New conversation"


class ConversationResponse(BaseModel):
    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    query: str
    conversation_id: Optional[UUID] = None


class SourceReference(BaseModel):
    document_id: UUID
    chunk_id: Optional[UUID]
    label: str
    score: Optional[str] = None


class ChatResponse(BaseModel):
    conversation_id: UUID
    answer: str
    sources: List[SourceReference]
