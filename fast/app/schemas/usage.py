from pydantic import BaseModel
from typing import Dict


class UsageSummary(BaseModel):
    plan: str
    limits: Dict[str, int]
    usage: Dict[str, int]
