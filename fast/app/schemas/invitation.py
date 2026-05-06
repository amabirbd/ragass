from datetime import datetime
from pydantic import BaseModel, EmailStr
from typing import Optional
from uuid import UUID


class InvitationCreate(BaseModel):
    email: EmailStr
    role: str = "member"


class InvitationAccept(BaseModel):
    token: str
    name: str
    password: str


class InvitationResponse(BaseModel):
    id: UUID
    email: EmailStr
    role: str
    tenant_id: UUID
    expires_at: datetime
    accepted_at: Optional[datetime]

    class Config:
        from_attributes = True
