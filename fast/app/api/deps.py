from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.core.security import verify_token
from app.services.user_service import UserService
from typing import Dict


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def get_db() -> Session:
    """Database session dependency."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_tenant(request: Request) -> str:
    """Extract tenant ID from X-Tenant-ID header."""
    tenant_id = request.headers.get("X-Tenant-ID")
    if not tenant_id:
        raise HTTPException(status_code=400, detail="X-Tenant-ID header required")
    return tenant_id


def get_current_user(token: str = Depends(oauth2_scheme)) -> Dict[str, str]:
    """Validate JWT token and return user info."""
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = verify_token(token)
    if payload is None:
        raise credentials_exception
    user_id: str = payload.get("sub")
    tenant_id: str = payload.get("tenant_id")
    if user_id is None or tenant_id is None:
        raise credentials_exception
    return {"user_id": user_id, "tenant_id": tenant_id}


def require_admin(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)) -> Dict[str, str]:
    user = UserService.get_user_by_id(db, current_user["user_id"], current_user["tenant_id"])
    if not user or user.role not in {"owner", "admin"}:
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user