from __future__ import annotations

from typing import Any, Dict, List, Optional

import httpx

from .config import get_settings


class APIClient:
    """Thin wrapper around the FastAPI backend."""

    def __init__(self):
        settings = get_settings()
        self._client = httpx.Client(base_url=settings.backend_url, timeout=30.0)

    def _handle(self, response: httpx.Response) -> Any:
        response.raise_for_status()
        return response.json()

    def list_documents(self) -> Dict[str, Any]:
        return self._handle(self._client.get("/api/v1/documents"))

    def upload_document(self, uploaded_file, description: str | None = None) -> Dict[str, Any]:
        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                uploaded_file.type or "application/octet-stream",
            )
        }
        data = {"description": description or ""}
        return self._handle(self._client.post("/api/v1/documents/upload", files=files, data=data))

    def chat_query(
        self, query: str, document_ids: Optional[List[str]] = None, chat_session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        payload = {"query": query, "document_ids": document_ids, "chat_session_id": chat_session_id}
        return self._handle(self._client.post("/api/v1/chat/query", json=payload))

    def chat_history(self, chat_session_id: str) -> Dict[str, Any]:
        return self._handle(self._client.get(f"/api/v1/chat/{chat_session_id}/history"))

    def recent_events(self) -> Dict[str, Any]:
        return self._handle(self._client.get("/api/v1/chat/events"))

    def list_eval_runs(self) -> Dict[str, Any]:
        return self._handle(self._client.get("/api/v1/eval/runs"))

    def trigger_eval(self, name: Optional[str] = None) -> Dict[str, Any]:
        payload = {"name": name}
        return self._handle(self._client.post("/api/v1/eval/run", json=payload))

    def health_check(self) -> Dict[str, Any]:
        return self._handle(self._client.get("/api/v1/health"))
