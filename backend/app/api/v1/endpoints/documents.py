from __future__ import annotations

from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status, Form
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db.models import Document
from backend.app.db.session import get_db
from backend.app.rag.doc_ingestion import ingest_document
from backend.app.rag.doc_processing import parse_document
from backend.app.rag.index_builder import build_index_for_version
from backend.app.schemas.document import DocumentListResponse, DocumentSchema, DocumentUploadResponse

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    description: str | None = Form(default=None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> DocumentUploadResponse:
    file_bytes = await file.read()
    document, version = ingest_document(
        db,
        file_name=file.filename or "uploaded_file",
        file_bytes=file_bytes,
        file_type=file.content_type or "application/octet-stream",
        description=description,
    )
    chunks = parse_document(version)
    build_index_for_version(db, version, chunks)
    return DocumentUploadResponse(document_id=document.id, version_id=version.id, status=version.status)


@router.get("", response_model=DocumentListResponse)
def list_documents(db: Session = Depends(get_db)) -> DocumentListResponse:
    docs = db.execute(select(Document)).scalars().all()
    return DocumentListResponse(items=docs, total=len(docs))


@router.get("/{document_id}", response_model=DocumentSchema)
def get_document(document_id: UUID, db: Session = Depends(get_db)) -> DocumentSchema:
    document = db.get(Document, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document
