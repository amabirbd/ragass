from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.models.tenant import Tenant


class TenantService:
    """Service for tenant operations."""

    @staticmethod
    def get_tenant_by_id(db: Session, tenant_id: str) -> Optional[Tenant]:
        """Get tenant by ID."""
        return db.query(Tenant).filter(Tenant.id == tenant_id).first()

    @staticmethod
    def get_tenant_by_api_key(db: Session, api_key: str) -> Optional[Tenant]:
        """Get tenant by API key."""
        return db.query(Tenant).filter(Tenant.api_key == api_key).first()

    @staticmethod
    def get_tenant_by_slug(db: Session, slug: str) -> Optional[Tenant]:
        """Get tenant by slug."""
        return db.query(Tenant).filter(Tenant.slug == slug).first()

    @staticmethod
    def create_tenant(db: Session, name: str, domain: Optional[str] = None, api_key: Optional[str] = None, slug: Optional[str] = None, plan: str = "free") -> Tenant:
        """Create a new tenant."""
        tenant = Tenant(name=name, domain=domain, api_key=api_key, slug=slug, plan=plan)
        db.add(tenant)
        db.commit()
        db.refresh(tenant)
        return tenant

    @staticmethod
    def list_tenants(db: Session) -> List[Tenant]:
        """List all tenants."""
        return db.query(Tenant).all()

    @staticmethod
    def update_tenant(db: Session, tenant_id: str, **kwargs) -> Optional[Tenant]:
        """Update tenant fields."""
        tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if tenant:
            for key, value in kwargs.items():
                setattr(tenant, key, value)
            db.commit()
            db.refresh(tenant)
        return tenant

    @staticmethod
    def delete_tenant(db: Session, tenant_id: str) -> bool:
        """Delete a tenant."""
        tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if tenant:
            db.delete(tenant)
            db.commit()
            return True
        return False