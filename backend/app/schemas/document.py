from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class DocumentVersionSchema(BaseModel):
    id: UUID
    version_number: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentSchema(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    file_type: str
    created_at: datetime
    updated_at: datetime
    versions: List[DocumentVersionSchema] = Field(default_factory=list)

    class Config:
        from_attributes = True


class DocumentUploadResponse(BaseModel):
    document_id: UUID
    version_id: UUID
    status: str


class DocumentListResponse(BaseModel):
    items: List[DocumentSchema]
    total: int
