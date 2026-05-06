from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List
from .base_model import BaseModel


class Tenant(BaseModel):
    """Tenant model for multitenancy."""
    __tablename__ = "tenants"

    name: Mapped[str] = mapped_column(index=True)
    slug: Mapped[Optional[str]] = mapped_column(unique=True, index=True, nullable=True)
    domain: Mapped[Optional[str]] = mapped_column(unique=True, nullable=True)
    api_key: Mapped[Optional[str]] = mapped_column(unique=True, nullable=True)
    plan: Mapped[str] = mapped_column(default="free")
    is_active: Mapped[bool] = mapped_column(default=True)

    # Relationships
    users: Mapped[List["User"]] = relationship(back_populates="tenant")
    invitations: Mapped[List["Invitation"]] = relationship(back_populates="tenant")
    documents: Mapped[List["Document"]] = relationship(back_populates="tenant")
    conversations: Mapped[List["Conversation"]] = relationship(back_populates="tenant")
    usage_events: Mapped[List["UsageEvent"]] = relationship(back_populates="tenant")
    api_key_secrets: Mapped[List["ApiKeySecret"]] = relationship(back_populates="tenant")