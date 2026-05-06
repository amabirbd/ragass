from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime


class TenantCreate(BaseModel):
    name: str
    slug: Optional[str] = None
    domain: Optional[str] = None
    api_key: Optional[str] = None
    plan: str = "free"


class TenantResponse(BaseModel):
    id: UUID
    name: str
    slug: Optional[str]
    domain: Optional[str]
    api_key: Optional[str]
    plan: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TenantUpdate(BaseModel):
    name: Optional[str] = None
    slug: Optional[str] = None
    domain: Optional[str] = None
    api_key: Optional[str] = None
    plan: Optional[str] = None
    is_active: Optional[bool] = None