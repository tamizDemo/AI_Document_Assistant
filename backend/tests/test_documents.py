def test_document_upload_flow(client):
    files = {"file": ("sample.txt", b"hello world", "text/plain")}
    response = client.post("/api/v1/documents/upload", files=files, data={"description": "Sample"})
    assert response.status_code == 201
    payload = response.json()
    assert payload["document_id"]
    assert payload["status"] in {"processed", "indexed", "uploaded"}

    list_resp = client.get("/api/v1/documents")
    assert list_resp.status_code == 200
    assert list_resp.json()["total"] >= 1
