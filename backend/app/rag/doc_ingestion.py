from __future__ import annotations

from pathlib import Path
from typing import Tuple
from uuid import UUID

from loguru import logger
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.db.models import Document, DocumentVersion


def _derive_version(db: Session, document_id: UUID) -> int:
    existing_versions = db.execute(
        select(DocumentVersion.version_number).where(DocumentVersion.document_id == document_id)
    ).scalars()
    return max(existing_versions, default=0) + 1


def _persist_file(target_path: Path, data: bytes) -> str:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_bytes(data)
    return str(target_path)


def ingest_document(
    db: Session,
    *,
    file_name: str,
    file_bytes: bytes,
    file_type: str,
    description: str | None = None,
    owner_id: str | None = None,
) -> Tuple[Document, DocumentVersion]:
    """Persist uploaded file and create metadata entries."""
    settings = get_settings()
    document = Document(name=file_name, description=description, file_type=file_type, owner_id=owner_id)
    db.add(document)
    db.flush()

    version_number = _derive_version(db, document.id)
    file_path = Path(settings.doc_storage_path) / f"{document.id}" / f"v{version_number}_{file_name}"
    stored_path = _persist_file(file_path, file_bytes)

    version = DocumentVersion(
        document_id=document.id,
        version_number=version_number,
        original_file_path=stored_path,
        status="uploaded",
    )
    db.add(version)
    db.commit()
    db.refresh(document)
    db.refresh(version)
    logger.info("Document %s stored at %s", document.id, stored_path)
    return document, version
