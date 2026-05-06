import shutil
from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from typing import List
from app.api.deps import get_db, get_current_user
from app.rag.ingest import SUPPORTED_EXTENSIONS, ingest_file, ingest_url
from app.schemas.document import DocumentResponse, UrlIngestRequest
from app.services.document_service import DocumentService
from app.services.usage_service import UsageService


router = APIRouter(prefix="/documents", tags=["Documents"])
UPLOAD_DIR = "uploads"


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(file: UploadFile = File(...), current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    extension = Path(file.filename).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Supported file types: PDF, DOCX, TXT, Markdown, CSV, JSON")
    tenant_id = current_user["tenant_id"]
    storage_path = DocumentService.safe_storage_path(UPLOAD_DIR, tenant_id, file.filename)
    with open(storage_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    document = DocumentService.create_document(db, tenant_id, current_user["user_id"], file.filename, file.content_type, storage_path)
    try:
        DocumentService.mark_processing(db, document)
        chunks = ingest_file(storage_path, tenant_id)
        for chunk in chunks:
            page_number = chunk.metadata.get("page") if chunk.metadata else None
            DocumentService.create_chunk(db, tenant_id, document.id, chunk.page_content, page_number)
        document = DocumentService.mark_indexed(db, document, len(chunks))
        UsageService.track(db, tenant_id, "document_uploaded", user_id=current_user["user_id"])
        UsageService.track(db, tenant_id, "chunks_indexed", len(chunks), user_id=current_user["user_id"])
        return document
    except Exception as exc:
        DocumentService.mark_failed(db, document, str(exc))
        raise HTTPException(status_code=400, detail="Document ingestion failed")


@router.post("/url", response_model=DocumentResponse)
def upload_url(payload: UrlIngestRequest, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    if not payload.url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="URL must start with http:// or https://")
    tenant_id = current_user["tenant_id"]
    document = DocumentService.create_document(db, tenant_id, current_user["user_id"], payload.url, "text/html", payload.url)
    try:
        DocumentService.mark_processing(db, document)
        chunks = ingest_url(payload.url, tenant_id)
        for chunk in chunks:
            DocumentService.create_chunk(db, tenant_id, document.id, chunk.page_content, None)
        document = DocumentService.mark_indexed(db, document, len(chunks))
        UsageService.track(db, tenant_id, "url_ingested", user_id=current_user["user_id"])
        UsageService.track(db, tenant_id, "chunks_indexed", len(chunks), user_id=current_user["user_id"])
        return document
    except Exception as exc:
        DocumentService.mark_failed(db, document, str(exc))
        raise HTTPException(status_code=400, detail="URL ingestion failed")


@router.get("/", response_model=List[DocumentResponse])
def list_documents(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    return DocumentService.list_documents(db, current_user["tenant_id"])
