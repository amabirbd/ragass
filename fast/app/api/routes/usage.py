from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_user
from app.schemas.usage import UsageSummary
from app.services.usage_service import UsageService


router = APIRouter(prefix="/usage", tags=["Usage"])


@router.get("/summary", response_model=UsageSummary)
def get_usage_summary(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    return UsageService.summary(db, current_user["tenant_id"])
