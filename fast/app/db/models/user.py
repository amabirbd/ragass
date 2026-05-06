from sqlalchemy import UUID, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List
from .base_model import BaseModel


class User(BaseModel):
    """User model with tenant isolation."""
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column()
    name: Mapped[str] = mapped_column()
    tenant_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tenants.id"))
    role: Mapped[str] = mapped_column(default="member")
    is_active: Mapped[bool] = mapped_column(default=True)

    # Relationships
    tenant: Mapped["Tenant"] = relationship(back_populates="users")
    uploaded_documents: Mapped[List["Document"]] = relationship(back_populates="uploaded_by")
    conversations: Mapped[List["Conversation"]] = relationship(back_populates="user")
    messages: Mapped[List["Message"]] = relationship(back_populates="user")