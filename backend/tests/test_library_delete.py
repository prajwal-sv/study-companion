from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from redis.exceptions import RedisError

from backend.core.auth.current_user import get_current_user
from backend.core.db.database import get_db
from backend.features.library import router as library_router
from backend.features.library import service
from backend.main import app


def query_returning(value):
    query = Mock()
    query.filter.return_value.with_for_update.return_value.first.return_value = value
    return query


def test_delete_document_removes_chunks_file_and_cached_answers(tmp_path, monkeypatch):
    pdf_path = tmp_path / "study.pdf"
    pdf_path.write_bytes(b"%PDF")
    document = SimpleNamespace(storage_url=str(pdf_path))
    document_query = query_returning(document)
    chunks_query = Mock()
    redis = Mock()
    redis.scan_iter.return_value = ["answer:7:cached"]
    db = Mock()
    db.query.side_effect = [document_query, chunks_query]
    monkeypatch.setattr(service, "get_redis", lambda: redis)

    result = service.delete_document(db, user_id=7, document_id=12)

    assert result == {"deleted": True, "id": 12}
    chunks_query.filter.return_value.delete.assert_called_once_with(synchronize_session=False)
    db.delete.assert_called_once_with(document)
    db.commit.assert_called_once()
    redis.scan_iter.assert_called_once_with("answer:7:*")
    redis.delete.assert_called_once_with("answer:7:cached")
    assert not pdf_path.exists()


def test_delete_document_cannot_delete_another_users_document(monkeypatch):
    db = Mock()
    db.query.return_value = query_returning(None)
    redis = Mock()
    monkeypatch.setattr(service, "get_redis", lambda: redis)

    with pytest.raises(HTTPException) as error:
        service.delete_document(db, user_id=7, document_id=12)

    assert error.value.status_code == 404
    db.commit.assert_not_called()
    redis.scan_iter.assert_not_called()


def test_delete_document_does_not_commit_if_cached_answers_cannot_be_cleared(tmp_path, monkeypatch):
    pdf_path = tmp_path / "study.pdf"
    pdf_path.write_bytes(b"%PDF")
    document = SimpleNamespace(storage_url=str(pdf_path))
    db = Mock()
    db.query.return_value = query_returning(document)
    redis = Mock()
    redis.scan_iter.side_effect = RedisError("redis unavailable")
    monkeypatch.setattr(service, "get_redis", lambda: redis)

    with pytest.raises(HTTPException) as error:
        service.delete_document(db, user_id=7, document_id=12)

    assert error.value.status_code == 503
    db.commit.assert_not_called()
    assert pdf_path.exists()


def test_delete_document_route_uses_authenticated_user(monkeypatch):
    calls = {}

    def delete(db, user_id, document_id):
        calls.update(db=db, user_id=user_id, document_id=document_id)
        return {"deleted": True, "id": document_id}

    db = object()
    monkeypatch.setattr(library_router, "delete_document", delete)
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=7)
    app.dependency_overrides[get_db] = lambda: db
    try:
        response = TestClient(app).delete("/api/library/documents/12")
    finally:
        app.dependency_overrides.pop(get_current_user, None)
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    assert response.json() == {"deleted": True, "id": 12}
    assert calls == {"db": db, "user_id": 7, "document_id": 12}


def test_ingestion_stops_if_document_was_deleted_during_embedding(monkeypatch):
    document = SimpleNamespace(status="queued", storage_url="uploads/12.pdf")
    db = Mock()
    db.query.side_effect = [
        query_returning(document),
        query_returning(None),
    ]
    monkeypatch.setattr(service, "SessionLocal", lambda: db)
    monkeypatch.setattr(service, "read_pdf", lambda _path: [{"page": 1, "text": "study notes"}])
    monkeypatch.setattr(service, "embed_texts", lambda _texts: [[0.0] * 3072])

    service.ingest_document(12)

    db.add.assert_not_called()
    db.commit.assert_called_once()
    db.close.assert_called_once()
