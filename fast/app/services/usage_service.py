from sqlalchemy import func
from sqlalchemy.orm import Session
from typing import Dict, Optional
from app.db.models.tenant import Tenant
from app.db.models.usage import UsageEvent


PLAN_LIMITS = {
    "free": {"users": 3, "documents": 25, "messages": 200, "tokens": 100000},
    "starter": {"users": 10, "documents": 250, "messages": 2000, "tokens": 1000000},
    "team": {"users": 50, "documents": 2500, "messages": 20000, "tokens": 10000000},
}


class UsageService:
    @staticmethod
    def track(db: Session, tenant_id: str, event_type: str, quantity: int = 1, unit: str = "count", user_id: Optional[str] = None) -> UsageEvent:
        event = UsageEvent(tenant_id=tenant_id, user_id=user_id, event_type=event_type, quantity=quantity, unit=unit)
        db.add(event)
        db.commit()
        db.refresh(event)
        return event

    @staticmethod
    def summary(db: Session, tenant_id: str) -> Dict[str, object]:
        tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
        rows = db.query(UsageEvent.event_type, func.sum(UsageEvent.quantity)).filter(UsageEvent.tenant_id == tenant_id).group_by(UsageEvent.event_type).all()
        usage = {event_type: int(total or 0) for event_type, total in rows}
        plan = tenant.plan if tenant else "free"
        return {"plan": plan, "limits": PLAN_LIMITS.get(plan, PLAN_LIMITS["free"]), "usage": usage}
