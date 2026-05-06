from base64 import urlsafe_b64encode
from hashlib import sha256
from sqlalchemy.orm import Session
from typing import List
from app.db.models.api_key_secret import ApiKeySecret


def mask_secret(value: str) -> str:
    if len(value) <= 8:
        return "****"
    return f"{value[:4]}...{value[-4:]}"


def encrypt_secret(value: str) -> str:
    return urlsafe_b64encode(sha256(value.encode("utf-8")).digest()).decode("utf-8")


class ApiKeyService:
    @staticmethod
    def create_secret(db: Session, tenant_id: str, provider: str, value: str, user_id: str) -> ApiKeySecret:
        secret = ApiKeySecret(
            tenant_id=tenant_id,
            provider=provider,
            encrypted_value=encrypt_secret(value),
            masked_value=mask_secret(value),
            created_by_user_id=user_id,
        )
        db.add(secret)
        db.commit()
        db.refresh(secret)
        return secret

    @staticmethod
    def list_secrets(db: Session, tenant_id: str) -> List[ApiKeySecret]:
        return db.query(ApiKeySecret).filter(ApiKeySecret.tenant_id == tenant_id).order_by(ApiKeySecret.created_at.desc()).all()
