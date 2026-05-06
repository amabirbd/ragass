from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.api.deps import get_db, get_current_tenant, get_current_user
from app.schemas.user import UserCreate, UserResponse
from app.services.user_service import UserService


router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", response_model=UserResponse)
def create_user(user: UserCreate, tenant_id: str = Depends(get_current_tenant), db: Session = Depends(get_db)):
    """Create a new user within the tenant."""
    existing = UserService.get_user_by_email(db, user.email, tenant_id)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    new_user = UserService.create_user(db, user.email, user.password, user.name, tenant_id, role=user.role)
    return new_user


@router.get("/", response_model=List[UserResponse])
def get_users(tenant_id: str = Depends(get_current_tenant), db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """List all users within the tenant."""
    return UserService.list_users(db, tenant_id)


@router.get("/me", response_model=UserResponse)
def get_me(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get current user info."""
    user = UserService.get_user_by_id(db, current_user["user_id"], current_user["tenant_id"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user