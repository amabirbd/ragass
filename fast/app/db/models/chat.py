from sqlalchemy import UUID, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, Optional
from .base_model import BaseModel


class Conversation(BaseModel):
    __tablename__ = "conversations"

    tenant_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tenants.id"), index=True)
    user_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column(default="New conversation")

    tenant: Mapped["Tenant"] = relationship(back_populates="conversations")
    user: Mapped["User"] = relationship(back_populates="conversations")
    messages: Mapped[List["Message"]] = relationship(back_populates="conversation")


class Message(BaseModel):
    __tablename__ = "messages"

    tenant_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tenants.id"), index=True)
    conversation_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("conversations.id"), index=True)
    user_id: Mapped[Optional[UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    role: Mapped[str] = mapped_column()
    content: Mapped[str] = mapped_column(Text)
    prompt_tokens: Mapped[int] = mapped_column(default=0)
    completion_tokens: Mapped[int] = mapped_column(default=0)

    conversation: Mapped["Conversation"] = relationship(back_populates="messages")
    user: Mapped[Optional["User"]] = relationship(back_populates="messages")
    sources: Mapped[List["MessageSource"]] = relationship(back_populates="message")


class MessageSource(BaseModel):
    __tablename__ = "message_sources"

    message_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("messages.id"), index=True)
    document_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("documents.id"), index=True)
    chunk_id: Mapped[Optional[UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("document_chunks.id"), nullable=True)
    score: Mapped[Optional[str]] = mapped_column(nullable=True)
    label: Mapped[str] = mapped_column()

    message: Mapped["Message"] = relationship(back_populates="sources")
