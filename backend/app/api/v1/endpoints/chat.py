from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db.models import ChatSession, QueryEvent
from backend.app.db.session import get_db
from backend.app.rag.agent import AgentOrchestrator, log_query_event
from backend.app.schemas.chat import (
    ChatHistoryResponse,
    ChatQueryRequest,
    ChatQueryResponse,
    QueryEventListResponse,
)

router = APIRouter(prefix="/chat", tags=["chat"])


def _get_or_create_session(db: Session, chat_session_id: UUID | None, document_ids: list[UUID] | None) -> ChatSession:
    if chat_session_id:
        chat_session = db.get(ChatSession, chat_session_id)
        if not chat_session:
            raise HTTPException(status_code=404, detail="Chat session not found")
        return chat_session

    chat_session = ChatSession(document_scope={"document_ids": document_ids})
    db.add(chat_session)
    db.commit()
    db.refresh(chat_session)
    return chat_session


@router.post("/query", response_model=ChatQueryResponse)
async def query_documents(payload: ChatQueryRequest, db: Session = Depends(get_db)) -> ChatQueryResponse:
    chat_session = _get_or_create_session(db, payload.chat_session_id, payload.document_ids)
    orchestrator = AgentOrchestrator(db)
    agent_answer, retrieved_context = await orchestrator.run(
        chat_session=chat_session, query=payload.query, document_ids=payload.document_ids
    )
    log_query_event(
        db,
        chat_session=chat_session,
        user_query=payload.query,
        agent_answer=agent_answer,
        retrieved_context=retrieved_context,
    )
    return ChatQueryResponse(
        chat_session_id=chat_session.id,
        answer=agent_answer.answer,
        citations=agent_answer.citations,
        debug={
            "rewritten_query": agent_answer.rewritten_query,
            "retrieval_latency_ms": agent_answer.retrieval_latency_ms,
            "total_latency_ms": agent_answer.total_latency_ms,
        },
    )


@router.get("/events", response_model=QueryEventListResponse)
def recent_events(limit: int = 20, db: Session = Depends(get_db)) -> QueryEventListResponse:
    events = (
        db.execute(select(QueryEvent).order_by(QueryEvent.created_at.desc()).limit(limit)).scalars().all()
    )
    return QueryEventListResponse(items=events)


@router.get("/{chat_session_id}/history", response_model=ChatHistoryResponse)
def chat_history(chat_session_id: UUID, db: Session = Depends(get_db)) -> ChatHistoryResponse:
    chat_session = db.get(ChatSession, chat_session_id)
    if not chat_session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    events = db.execute(select(QueryEvent).where(QueryEvent.chat_session_id == chat_session_id)).scalars().all()
    return ChatHistoryResponse(items=events)
