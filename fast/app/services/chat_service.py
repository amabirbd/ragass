from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from app.db.models.chat import Conversation, Message, MessageSource


class ChatService:
    @staticmethod
    def create_conversation(db: Session, tenant_id: str, user_id: str, title: str = "New conversation") -> Conversation:
        conversation = Conversation(tenant_id=tenant_id, user_id=user_id, title=title)
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        return conversation

    @staticmethod
    def list_conversations(db: Session, tenant_id: str, user_id: str) -> List[Conversation]:
        return db.query(Conversation).filter(Conversation.tenant_id == tenant_id, Conversation.user_id == user_id).order_by(Conversation.updated_at.desc()).all()

    @staticmethod
    def get_conversation(db: Session, tenant_id: str, conversation_id: UUID) -> Optional[Conversation]:
        return db.query(Conversation).filter(Conversation.tenant_id == tenant_id, Conversation.id == conversation_id).first()

    @staticmethod
    def add_message(db: Session, tenant_id: str, conversation_id: UUID, role: str, content: str, user_id: Optional[str] = None, prompt_tokens: int = 0, completion_tokens: int = 0) -> Message:
        message = Message(
            tenant_id=tenant_id,
            conversation_id=conversation_id,
            user_id=user_id,
            role=role,
            content=content,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        return message

    @staticmethod
    def add_source(db: Session, message_id: UUID, document_id: UUID, chunk_id: Optional[UUID], label: str, score: Optional[str]) -> MessageSource:
        source = MessageSource(message_id=message_id, document_id=document_id, chunk_id=chunk_id, label=label, score=score)
        db.add(source)
        db.commit()
        db.refresh(source)
        return source
