from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.api.deps import get_db, get_current_user
from app.db.models.document import Document, DocumentChunk
from app.rag.retriever import similarity_search
from app.schemas.document import SearchRequest, SearchResult
from app.services.usage_service import UsageService


router = APIRouter(prefix="/search", tags=["Search"])


@router.post("/", response_model=List[SearchResult])
def search_knowledge(payload: SearchRequest, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    tenant_id = current_user["tenant_id"]
    results = []
    for doc, score in similarity_search(tenant_id, payload.query, payload.limit):
        text = doc.page_content
        chunk = db.query(DocumentChunk).filter(DocumentChunk.tenant_id == tenant_id, DocumentChunk.text == text).first()
        document = db.query(Document).filter(Document.tenant_id == tenant_id, Document.id == chunk.document_id).first() if chunk else None
        if document:
            results.append(SearchResult(document_id=document.id, chunk_id=chunk.id, filename=document.filename, page_number=chunk.page_number, text=text, score=str(score)))
    UsageService.track(db, tenant_id, "search", user_id=current_user["user_id"])
    return results
