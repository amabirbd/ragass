from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.api.deps import get_db, require_admin
from app.schemas.invitation import InvitationCreate, InvitationResponse
from app.services.invitation_service import InvitationService
from app.services.usage_service import UsageService


router = APIRouter(prefix="/invites", tags=["Invites"])


@router.post("/", response_model=InvitationResponse)
def create_invite(payload: InvitationCreate, current_user: dict = Depends(require_admin), db: Session = Depends(get_db)):
    invitation = InvitationService.create_invitation(db, payload.email, payload.role, current_user["tenant_id"], current_user["user_id"])
    UsageService.track(db, current_user["tenant_id"], "invite_created", user_id=current_user["user_id"])
    return invitation


@router.get("/", response_model=List[InvitationResponse])
def list_invites(current_user: dict = Depends(require_admin), db: Session = Depends(get_db)):
    return InvitationService.list_invitations(db, current_user["tenant_id"])
