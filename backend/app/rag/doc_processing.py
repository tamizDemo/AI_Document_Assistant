from __future__ import annotations

import json
from pathlib import Path
from typing import List

from loguru import logger

from backend.app.core.config import get_settings
from backend.app.db.models import DocumentVersion

try:  # pragma: no cover - external dependency
    from docling.document_converter import DocumentConverter
except Exception:
    DocumentConverter = None


def _fallback_parse(file_path: Path) -> List[dict]:
    text = file_path.read_text(errors="ignore")
    return [{"text": text, "metadata": {"source_path": str(file_path)}}]


def parse_document(version: DocumentVersion) -> List[dict]:
    """Parse a document version into structured text chunks."""
    settings = get_settings()
    file_path = Path(version.original_file_path)
    parsed_path = Path(settings.parsed_storage_path) / f"{version.id}.json"
    chunks: List[dict]

    if DocumentConverter:
        try:
            converter = DocumentConverter()
            dl_doc = converter.convert(file_path)
            chunks = []
            for page in dl_doc.pages:
                chunks.append(
                    {
                        "text": page.text,
                        "metadata": {
                            "page": page.number,
                            "doc_version_id": str(version.id),
                            "source_path": str(file_path),
                        },
                    }
                )
        except Exception as exc:  # fall back gracefully
            logger.warning("Docling parsing failed, falling back to plain text: %s", exc)
            chunks = _fallback_parse(file_path)
    else:
        logger.warning("Docling not installed, using fallback parser.")
        chunks = _fallback_parse(file_path)

    parsed_path.parent.mkdir(parents=True, exist_ok=True)
    parsed_path.write_text(json.dumps(chunks, indent=2))
    version.parsed_text_path = str(parsed_path)
    version.status = "processed"
    return chunks
