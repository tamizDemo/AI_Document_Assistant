from __future__ import annotations

import time
from dataclasses import dataclass
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.db.models import ChunkIndex, Document, DocumentVersion


@dataclass
class RetrievedChunk:
    chunk_id: str
    text: str
    score: float
    metadata: dict


@dataclass
class RetrievedContext:
    chunks: List[RetrievedChunk]
    latency_ms: float


async def retrieve_context(
    db: Session,
    query: str,
    document_ids: Optional[List[str]] = None,
    top_k: int | None = None,
) -> RetrievedContext:
    """Retrieve chunks scoped by document ids (falls back to metadata search)."""
    start = time.perf_counter()
    settings = get_settings()
    limit = top_k or settings.rag_top_k

    stmt = select(ChunkIndex, Document, DocumentVersion).join(DocumentVersion).join(Document)
    if document_ids:
        stmt = stmt.where(Document.id.in_(document_ids))
    stmt = stmt.limit(limit)

    rows = db.execute(stmt).all()
    chunks: List[RetrievedChunk] = []
    for row in rows:
        chunk, document, version = row
        metadata = chunk.metadata or {}
        metadata.update(
            {
                "document_id": str(document.id),
                "document_name": document.name,
                "version_id": str(version.id),
                "page": chunk.start_page,
            }
        )
        text = metadata.get("text", "")
        score = 1.0  # Placeholder; PGVector search would supply a similarity score
        chunks.append(RetrievedChunk(chunk_id=chunk.chunk_id, text=text, score=score, metadata=metadata))

    latency_ms = (time.perf_counter() - start) * 1000
    return RetrievedContext(chunks=chunks, latency_ms=latency_ms)
