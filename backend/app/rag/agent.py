from __future__ import annotations

import textwrap
from dataclasses import dataclass
from typing import List, Optional

from loguru import logger
from sqlalchemy.orm import Session

from backend.app.db.models import ChatSession, QueryEvent
from backend.app.rag.llm_client import LLMClient, LLMResponse
from backend.app.rag.retriever import RetrievedChunk, RetrievedContext, retrieve_context


@dataclass
class AgentAnswer:
    answer: str
    citations: List[dict]
    rewritten_query: Optional[str]
    retrieval_latency_ms: float
    total_latency_ms: float


class AgentOrchestrator:
    """Simple agentic loop composed of lightweight tools."""

    def __init__(self, db: Session):
        self.db = db
        self.llm = LLMClient()

    async def run(
        self,
        *,
        chat_session: ChatSession,
        query: str,
        document_ids: Optional[List[str]] = None,
    ) -> tuple[AgentAnswer, RetrievedContext]:
        rewritten_query = self.tool_query_rewriter(query)
        retrieval = await self.tool_document_search(rewritten_query or query, document_ids)

        if not retrieval.chunks:
            logger.warning("No chunks retrieved for query: %s", query)
            answer_text = "No relevant content found in the selected documents."
            citations: List[dict] = []
        else:
            summary = self.tool_summarize_document(retrieval.chunks)
            answer_text, citations = self.tool_answer_with_citations(query, summary, retrieval.chunks)

        total_latency = retrieval.latency_ms  # we keep LLM time small for now
        answer = AgentAnswer(
            answer=answer_text,
            citations=citations,
            rewritten_query=rewritten_query,
            retrieval_latency_ms=retrieval.latency_ms,
            total_latency_ms=total_latency,
        )
        return answer, retrieval

    def tool_query_rewriter(self, query: str) -> Optional[str]:
        """Optionally rewrite the query for better recall."""
        if len(query) < 20:
            prompt = textwrap.dedent(
                f"""
                Rewrite the following short query to be more descriptive for document search.
                Query: {query}
                """
            )
            response: LLMResponse = self.llm.complete(prompt)
            return response.text.strip()
        return query

    async def tool_document_search(
        self, query: str, document_ids: Optional[List[str]] = None
    ) -> RetrievedContext:
        """Call the retriever to collect context."""
        return await retrieve_context(self.db, query=query, document_ids=document_ids)

    def tool_summarize_document(self, chunks: List[RetrievedChunk]) -> str:
        """Summarize retrieved chunks to keep prompt size manageable."""
        joined = "\n".join(chunk.text[:500] for chunk in chunks)
        prompt = textwrap.dedent(
            f"""
            Summarize the following context in a few concise bullet points.
            Context:
            {joined}
            """
        )
        response = self.llm.complete(prompt)
        return response.text.strip()

    def tool_answer_with_citations(
        self, question: str, summary: str, chunks: List[RetrievedChunk]
    ) -> tuple[str, List[dict]]:
        context = "\n".join(f"- {chunk.text[:800]}" for chunk in chunks)
        prompt = textwrap.dedent(
            f"""
            You are an AI assistant that must answer strictly based on the provided context.
            If the context does not answer the question, reply that the answer is unavailable.

            Question: {question}
            Context summary: {summary}
            Context details:
            {context}
            """
        )
        llm_response = self.llm.complete(prompt)
        citations = [
            {
                "document_id": chunk.metadata.get("document_id"),
                "document_name": chunk.metadata.get("document_name"),
                "version_id": chunk.metadata.get("version_id"),
                "page": chunk.metadata.get("page"),
                "snippet": chunk.text[:200],
            }
            for chunk in chunks
        ]
        return llm_response.text.strip(), citations


def log_query_event(
    db: Session,
    *,
    chat_session: ChatSession,
    user_query: str,
    agent_answer: AgentAnswer,
    retrieved_context: RetrievedContext,
) -> QueryEvent:
    """Persist observability data for the query."""
    event = QueryEvent(
        chat_session_id=chat_session.id,
        user_query=user_query,
        rewritten_query=agent_answer.rewritten_query,
        retrieved_chunks=[
            {
                "chunk_id": chunk.chunk_id,
                "score": chunk.score,
                "document_id": chunk.metadata.get("document_id"),
                "version_id": chunk.metadata.get("version_id"),
                "page": chunk.metadata.get("page"),
            }
            for chunk in retrieved_context.chunks
        ],
        answer=agent_answer.answer,
        latency_ms=int(agent_answer.total_latency_ms),
    )
    db.add(event)
    chat_session.last_activity_at = event.created_at
    db.commit()
    db.refresh(event)
    return event
