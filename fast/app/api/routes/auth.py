from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_tenant
from app.schemas.invitation import InvitationAccept
from app.schemas.user import UserCreate, UserLogin, Token, WorkspaceSignup
from app.services.invitation_service import InvitationService
from app.services.tenant_service import TenantService
from app.services.user_service import UserService
from app.core.security import create_access_token, create_refresh_token


router = APIRouter()


def build_tokens(user_id: str, tenant_id: str):
    access_token = create_access_token(data={"sub": user_id, "tenant_id": tenant_id})
    refresh_token = create_refresh_token(data={"sub": user_id, "tenant_id": tenant_id})
    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}


@router.post("/workspace-signup", response_model=Token)
def workspace_signup(payload: WorkspaceSignup, db: Session = Depends(get_db)):
    slug = payload.workspace_name.strip().lower().replace(" ", "-")
    tenant = TenantService.create_tenant(db, payload.workspace_name, slug=slug, plan="free")
    user = UserService.create_user(db, payload.email, payload.password, payload.name, str(tenant.id), role="owner")
    return build_tokens(str(user.id), str(tenant.id))


@router.post("/signup", response_model=Token)
def signup(user: UserCreate, tenant_id: str = Depends(get_current_tenant), db: Session = Depends(get_db)):
    """Sign up a new user within the tenant."""
    existing = UserService.get_user_by_email(db, user.email, tenant_id)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    new_user = UserService.create_user(db, user.email, user.password, user.name, tenant_id, role=user.role)
    return build_tokens(str(new_user.id), tenant_id)


@router.post("/login", response_model=Token)
def login(user: UserLogin, tenant_id: str = Depends(get_current_tenant), db: Session = Depends(get_db)):
    """Login user within the tenant."""
    authenticated_user = UserService.authenticate_user(db, user.email, user.password, tenant_id)
    if not authenticated_user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return build_tokens(str(authenticated_user.id), tenant_id)


@router.post("/accept-invite", response_model=Token)
def accept_invite(payload: InvitationAccept, db: Session = Depends(get_db)):
    invitation = InvitationService.get_pending_by_token(db, payload.token)
    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")
    existing = UserService.get_user_by_email(db, invitation.email, str(invitation.tenant_id))
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    user = UserService.create_user(db, invitation.email, payload.password, payload.name, str(invitation.tenant_id), role=invitation.role)
    InvitationService.mark_accepted(db, invitation)
    return build_tokens(str(user.id), str(invitation.tenant_id))