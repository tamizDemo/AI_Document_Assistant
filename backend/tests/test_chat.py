def test_chat_query_returns_answer(client):
    files = {"file": ("policy.txt", b"Refunds allowed within 30 days.", "text/plain")}
    upload = client.post("/api/v1/documents/upload", files=files)
    assert upload.status_code == 201
    document_id = upload.json()["document_id"]

    chat_payload = {"query": "What is the refund policy?", "document_ids": [document_id]}
    chat_resp = client.post("/api/v1/chat/query", json=chat_payload)
    assert chat_resp.status_code == 200
    data = chat_resp.json()
    assert data["answer"]
    assert data["citations"] is not None

    history_resp = client.get(f"/api/v1/chat/{data['chat_session_id']}/history")
    assert history_resp.status_code == 200
    assert len(history_resp.json()["items"]) >= 1
