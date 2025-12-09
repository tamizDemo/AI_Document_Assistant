from __future__ import annotations

from typing import List

from loguru import logger
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.db.models import ChunkIndex, DocumentVersion

try:  # pragma: no cover - optional dependency
    from llama_index.core import Document as LlamaDocument
    from llama_index.core import ServiceContext, VectorStoreIndex
    from llama_index.embeddings.openai import OpenAIEmbedding
    from llama_index.vector_stores.pgvector import PGVectorStore
except Exception:
    LlamaDocument = None
    ServiceContext = None
    VectorStoreIndex = None
    OpenAIEmbedding = None
    PGVectorStore = None


def build_index_for_version(db: Session, version: DocumentVersion, chunks: List[dict]) -> None:
    """Chunk text with LlamaIndex and store embeddings in PGVector."""
    settings = get_settings()
    if not chunks:
        logger.warning("No chunks to index for version %s", version.id)
        return

    if LlamaDocument and VectorStoreIndex and PGVectorStore:
        embedding = None
        if OpenAIEmbedding and settings.openai_api_key:
            embedding = OpenAIEmbedding(model=settings.embedding_model_name, api_key=settings.openai_api_key)
        vector_store = PGVectorStore.from_params(
            database=settings.database_url.replace("+psycopg", ""),
            collection_name=settings.pgvector_collection,
        )
        service_context = ServiceContext.from_defaults(embed_model=embedding) if embedding else None
        documents = [
            LlamaDocument(text=chunk["text"], metadata=chunk.get("metadata", {})) for chunk in chunks if chunk["text"]
        ]
        VectorStoreIndex.from_documents(documents, vector_store=vector_store, service_context=service_context)
        logger.info("Indexed %s chunks into PGVector", len(documents))
    else:
        logger.warning("LlamaIndex/PGVector not installed; skipping vector indexing.")

    for idx, chunk in enumerate(chunks):
        metadata = dict(chunk.get("metadata", {}))
        metadata["text"] = chunk.get("text", "")
        chunk_record = ChunkIndex(
            doc_version_id=version.id,
            chunk_id=f"{version.id}-{idx}",
            start_page=metadata.get("page"),
            end_page=metadata.get("page"),
            section_title=metadata.get("section_title"),
            metadata=metadata,
        )
        db.add(chunk_record)

    version.status = "indexed"
    db.commit()
    db.refresh(version)
