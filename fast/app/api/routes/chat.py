from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.api.deps import get_db, get_current_user
from app.db.models.document import Document, DocumentChunk
from app.rag.chain import build_workspace_answer
from app.rag.retriever import similarity_search
from app.schemas.chat import ChatRequest, ChatResponse, ConversationCreate, ConversationResponse, SourceReference
from app.services.chat_service import ChatService
from app.services.tenant_service import TenantService
from app.services.usage_service import UsageService
from app.services.user_service import UserService


router = APIRouter(prefix="/chat", tags=["Chat"])


GREETING_MESSAGES = {"hi", "hello", "hey", "good morning", "good afternoon", "good evening"}


def is_simple_greeting(query: str) -> bool:
    normalized = query.strip().lower().rstrip("!.?")
    return normalized in GREETING_MESSAGES


@router.post("/conversations", response_model=ConversationResponse)
def create_conversation(payload: ConversationCreate, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    return ChatService.create_conversation(db, current_user["tenant_id"], current_user["user_id"], payload.title)


@router.get("/conversations", response_model=List[ConversationResponse])
def list_conversations(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    return ChatService.list_conversations(db, current_user["tenant_id"], current_user["user_id"])


@router.post("/", response_model=ChatResponse)
def chat(payload: ChatRequest, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    tenant_id = current_user["tenant_id"]
    user = UserService.get_user_by_id(db, current_user["user_id"], tenant_id)
    tenant = TenantService.get_tenant_by_id(db, tenant_id)
    conversation = ChatService.get_conversation(db, tenant_id, payload.conversation_id) if payload.conversation_id else None
    if not conversation:
        conversation = ChatService.create_conversation(db, tenant_id, current_user["user_id"], payload.query[:80])
    ChatService.add_message(db, tenant_id, conversation.id, "user", payload.query, user_id=current_user["user_id"], prompt_tokens=len(payload.query.split()))
    retrieved = []
    context = ""
    try:
        if not is_simple_greeting(payload.query):
            retrieved = similarity_search(tenant_id, payload.query, 4)
            context = "\n\n".join(doc.page_content for doc, _ in retrieved)
        answer = build_workspace_answer(
            payload.query,
            context,
            user.name if user else "the current user",
            tenant.name if tenant else "this organization",
            bool(context),
        )
    except Exception:
        raise HTTPException(status_code=400, detail="No documents indexed or chain unavailable. Upload a document first.")
    assistant_message = ChatService.add_message(db, tenant_id, conversation.id, "assistant", answer, completion_tokens=len(answer.split()))
    sources = []
    for doc, score in retrieved:
        chunk = db.query(DocumentChunk).filter(DocumentChunk.tenant_id == tenant_id, DocumentChunk.text == doc.page_content).first()
        document = db.query(Document).filter(Document.tenant_id == tenant_id, Document.id == chunk.document_id).first() if chunk else None
        if document:
            label = f"{document.filename}" if chunk.page_number is None else f"{document.filename} p.{chunk.page_number}"
            ChatService.add_source(db, assistant_message.id, document.id, chunk.id, label, str(score))
            sources.append(SourceReference(document_id=document.id, chunk_id=chunk.id, label=label, score=str(score)))
    UsageService.track(db, tenant_id, "chat_message", user_id=current_user["user_id"])
    UsageService.track(db, tenant_id, "estimated_tokens", len(payload.query.split()) + len(answer.split()), unit="tokens", user_id=current_user["user_id"])
    return ChatResponse(conversation_id=conversation.id, answer=answer, sources=sources)
