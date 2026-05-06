from datetime import datetime, timedelta, timezone
from secrets import token_urlsafe
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.models.invitation import Invitation


class InvitationService:
    @staticmethod
    def create_invitation(db: Session, email: str, role: str, tenant_id: str, invited_by_user_id: Optional[str]) -> Invitation:
        invitation = Invitation(
            email=email,
            role=role,
            tenant_id=tenant_id,
            invited_by_user_id=invited_by_user_id,
            token=token_urlsafe(32),
            expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        )
        db.add(invitation)
        db.commit()
        db.refresh(invitation)
        return invitation

    @staticmethod
    def list_invitations(db: Session, tenant_id: str) -> List[Invitation]:
        return db.query(Invitation).filter(Invitation.tenant_id == tenant_id).order_by(Invitation.created_at.desc()).all()

    @staticmethod
    def get_pending_by_token(db: Session, token: str) -> Optional[Invitation]:
        return db.query(Invitation).filter(Invitation.token == token, Invitation.accepted_at.is_(None)).first()

    @staticmethod
    def mark_accepted(db: Session, invitation: Invitation) -> Invitation:
        invitation.accepted_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(invitation)
        return invitation
