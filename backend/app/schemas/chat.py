from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel


class CitationSchema(BaseModel):
    document_id: Optional[UUID]
    document_name: Optional[str]
    version_id: Optional[UUID]
    page: Optional[int]
    snippet: Optional[str]


class ChatQueryRequest(BaseModel):
    chat_session_id: Optional[UUID] = None
    document_ids: Optional[List[UUID]] = None
    query: str
    agent_mode: str = "default"


class ChatQueryResponse(BaseModel):
    chat_session_id: UUID
    answer: str
    citations: List[CitationSchema]
    debug: dict


class ChatHistoryItem(BaseModel):
    id: UUID
    user_query: str
    answer: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class ChatHistoryResponse(BaseModel):
    items: List[ChatHistoryItem]


class QueryEventSchema(BaseModel):
    id: UUID
    chat_session_id: UUID
    user_query: str
    latency_ms: Optional[int]
    retrieved_chunks: Optional[List[dict]]
    created_at: datetime

    class Config:
        from_attributes = True


class QueryEventListResponse(BaseModel):
    items: List[QueryEventSchema]
