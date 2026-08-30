import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from fastapi.testclient import TestClient  # noqa: E402
from graphrag_api.app import build_retriever, create_app  # noqa: E402

RETRIEVER = build_retriever()
APP = create_app(retriever=RETRIEVER)


def test_health_endpoint():
    with TestClient(APP) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_query_endpoint_returns_relevant_chunk():
    with TestClient(APP) as client:
        response = client.post("/query", json={"query": "What is Milvus used for?", "top_k": 2})
    assert response.status_code == 200
    results = response.json()["results"]
    assert len(results) > 0
    assert any("milvus" in r["text"].lower() for r in results)


def test_query_stream_endpoint_returns_sse_events():
    with TestClient(APP) as client:
        response = client.get("/query/stream", params={"q": "What is Neo4j?", "top_k": 1})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    body = response.text
    assert "data:" in body
    assert "event: done" in body
