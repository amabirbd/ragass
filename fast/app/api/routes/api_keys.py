from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.api.deps import get_db, require_admin
from app.schemas.api_key_secret import ApiKeySecretCreate, ApiKeySecretResponse
from app.services.api_key_service import ApiKeyService
from app.services.usage_service import UsageService


router = APIRouter(prefix="/api-keys", tags=["API Keys"])


@router.post("/", response_model=ApiKeySecretResponse)
def create_api_key(payload: ApiKeySecretCreate, current_user: dict = Depends(require_admin), db: Session = Depends(get_db)):
    secret = ApiKeyService.create_secret(db, current_user["tenant_id"], payload.provider, payload.value, current_user["user_id"])
    UsageService.track(db, current_user["tenant_id"], "api_key_saved", user_id=current_user["user_id"])
    return secret


@router.get("/", response_model=List[ApiKeySecretResponse])
def list_api_keys(current_user: dict = Depends(require_admin), db: Session = Depends(get_db)):
    return ApiKeyService.list_secrets(db, current_user["tenant_id"])
