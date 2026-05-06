from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.models.user import User
from app.core.security import get_password_hash, verify_password, validate_password


class UserService:
    """Service for user operations with tenant isolation."""

    @staticmethod
    def get_user_by_id(db: Session, user_id: str, tenant_id: str) -> Optional[User]:
        """Get user by ID within tenant."""
        return db.query(User).filter(User.id == user_id, User.tenant_id == tenant_id).first()

    @staticmethod
    def get_user_by_email(db: Session, email: str, tenant_id: str) -> Optional[User]:
        """Get user by email within tenant."""
        return db.query(User).filter(User.email == email, User.tenant_id == tenant_id).first()

    @staticmethod
    def create_user(db: Session, email: str, password: str, name: str, tenant_id: str, role: str = "member") -> User:
        """Create a new user within tenant."""
        validate_password(password)
        hashed_password = get_password_hash(password)
        user = User(email=email, hashed_password=hashed_password, name=name, tenant_id=tenant_id, role=role)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def list_users(db: Session, tenant_id: str) -> List[User]:
        """List all users within tenant."""
        return db.query(User).filter(User.tenant_id == tenant_id).all()

    @staticmethod
    def update_user(db: Session, user_id: str, tenant_id: str, **kwargs) -> Optional[User]:
        """Update user fields within tenant."""
        user = db.query(User).filter(User.id == user_id, User.tenant_id == tenant_id).first()
        if user:
            for key, value in kwargs.items():
                if key == "password":
                    validate_password(value)
                    value = get_password_hash(value)
                setattr(user, key, value)
            db.commit()
            db.refresh(user)
        return user

    @staticmethod
    def delete_user(db: Session, user_id: str, tenant_id: str) -> bool:
        """Delete user within tenant."""
        user = db.query(User).filter(User.id == user_id, User.tenant_id == tenant_id).first()
        if user:
            db.delete(user)
            db.commit()
            return True
        return False

    @staticmethod
    def authenticate_user(db: Session, email: str, password: str, tenant_id: str) -> Optional[User]:
        """Authenticate user within tenant."""
        user = UserService.get_user_by_email(db, email, tenant_id)
        if user and verify_password(password, user.hashed_password):
            return user
        return None