from sqlalchemy import UUID, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, Optional
from .base_model import BaseModel


class Document(BaseModel):
    __tablename__ = "documents"

    tenant_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tenants.id"), index=True)
    uploaded_by_user_id: Mapped[Optional[UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    filename: Mapped[str] = mapped_column()
    content_type: Mapped[Optional[str]] = mapped_column(nullable=True)
    storage_path: Mapped[str] = mapped_column()
    status: Mapped[str] = mapped_column(default="uploaded")
    chunk_count: Mapped[int] = mapped_column(default=0)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    tenant: Mapped["Tenant"] = relationship(back_populates="documents")
    uploaded_by: Mapped[Optional["User"]] = relationship(back_populates="uploaded_documents")
    chunks: Mapped[List["DocumentChunk"]] = relationship(back_populates="document")


class DocumentChunk(BaseModel):
    __tablename__ = "document_chunks"

    tenant_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tenants.id"), index=True)
    document_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("documents.id"), index=True)
    vector_id: Mapped[Optional[str]] = mapped_column(index=True, nullable=True)
    page_number: Mapped[Optional[int]] = mapped_column(nullable=True)
    text: Mapped[str] = mapped_column(Text)
    token_count: Mapped[int] = mapped_column(default=0)

    document: Mapped["Document"] = relationship(back_populates="chunks")
