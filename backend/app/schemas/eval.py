from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel


class EvalRunSchema(BaseModel):
    id: UUID
    name: str
    status: str
    created_at: datetime
    results: Optional[dict]

    class Config:
        from_attributes = True


class EvalRunListResponse(BaseModel):
    items: List[EvalRunSchema]


class EvalTriggerRequest(BaseModel):
    name: Optional[str] = None
