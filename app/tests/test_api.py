from fastapi.testclient import TestClient

from app.api.main import app

from uuid import uuid4
from unittest.mock import MagicMock

from app.core.config import HANDLER_CONFIG


def test_health_endpoint():
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_invalid_chat_request():
    with TestClient(app) as client:
        response = client.post(
            "/v1/chat",
            json={
                "session_id": "",
                "message": ""
            }
        )

    assert response.status_code == 422


def test_invalid_search_request():
    with TestClient(app) as client:
        response = client.post(
            "/v1/search",
            json={
                "query": "",
                "k": 3
            }
        )

    assert response.status_code == 422

def test_upload_document(tmp_path, monkeypatch):
    monkeypatch.setitem(
        HANDLER_CONFIG["data"],
        "path",
        str(tmp_path)
    )

    monkeypatch.setattr(
        "app.api.main.ChatHandler",
        MagicMock
    )

    with TestClient(app) as client:
        mock_handler = MagicMock()
        mock_handler.ingest_document.return_value = 10

        app.state.chat_handler = mock_handler

        response = client.post(
            "/v1/documents",
            files={
                "file": (
                    "test.pdf",
                    b"%PDF-1.4 fake PDF content",
                    "application/pdf"
                )
            }
        )

        assert response.status_code == 200

        data = response.json()

        assert data["filename"] == "test.pdf"
        assert data["status"] == "ingested"
        assert data["chunk_count"] == 10
        assert "document_id" in data

def test_get_document(tmp_path, monkeypatch):

    monkeypatch.setitem(
        HANDLER_CONFIG["data"],
        "path",
        str(tmp_path)
    )
    
    monkeypatch.setattr(
        "app.api.main.ChatHandler",
        MagicMock
    )
    
    with TestClient(app) as client:
        mock_handler = MagicMock()
        app.state.chat_handler = mock_handler

        upload_response = client.post(
            "/v1/documents",
            files={
                "file": (
                    "test.pdf",
                    b"%PDF-1.4 fake PDF content",
                    "application/pdf"
                )
            }
        )

        document_id = upload_response.json()["document_id"]

        response = client.get(f"/v1/documents/{document_id}")

        assert response.status_code == 200
        assert response.json()["document_id"] == document_id
        assert response.json()["filename"] == "test.pdf"


def test_get_unknown_document(tmp_path, monkeypatch):

    monkeypatch.setitem(
        HANDLER_CONFIG["data"],
        "path",
        str(tmp_path)
    )
    
    monkeypatch.setattr(
        "app.api.main.ChatHandler",
        MagicMock
    )

    with TestClient(app) as client:
        document_id = uuid4()

        response = client.get(f"/v1/documents/{document_id}")

        assert response.status_code == 404
        assert response.json()["detail"] == "Document not found."