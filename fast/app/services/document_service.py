from pathlib import Path
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from app.db.models.document import Document, DocumentChunk


class DocumentService:
    @staticmethod
    def create_document(db: Session, tenant_id: str, uploaded_by_user_id: Optional[str], filename: str, content_type: Optional[str], storage_path: str) -> Document:
        document = Document(
            tenant_id=tenant_id,
            uploaded_by_user_id=uploaded_by_user_id,
            filename=filename,
            content_type=content_type,
            storage_path=storage_path,
            status="uploaded",
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        return document

    @staticmethod
    def list_documents(db: Session, tenant_id: str) -> List[Document]:
        return db.query(Document).filter(Document.tenant_id == tenant_id).order_by(Document.created_at.desc()).all()

    @staticmethod
    def mark_processing(db: Session, document: Document) -> Document:
        document.status = "processing"
        db.commit()
        db.refresh(document)
        return document

    @staticmethod
    def mark_indexed(db: Session, document: Document, chunk_count: int) -> Document:
        document.status = "indexed"
        document.chunk_count = chunk_count
        document.error = None
        db.commit()
        db.refresh(document)
        return document

    @staticmethod
    def mark_failed(db: Session, document: Document, error: str) -> Document:
        document.status = "failed"
        document.error = error
        db.commit()
        db.refresh(document)
        return document

    @staticmethod
    def create_chunk(db: Session, tenant_id: str, document_id: UUID, text: str, page_number: Optional[int], vector_id: Optional[str] = None) -> DocumentChunk:
        chunk = DocumentChunk(
            tenant_id=tenant_id,
            document_id=document_id,
            text=text,
            page_number=page_number,
            vector_id=vector_id,
            token_count=max(1, len(text.split())),
        )
        db.add(chunk)
        db.commit()
        db.refresh(chunk)
        return chunk

    @staticmethod
    def safe_storage_path(base_dir: str, tenant_id: str, filename: str) -> str:
        tenant_dir = Path(base_dir) / tenant_id
        tenant_dir.mkdir(parents=True, exist_ok=True)
        return str(tenant_dir / Path(filename).name)
