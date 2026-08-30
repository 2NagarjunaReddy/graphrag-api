# graphrag-api

A FastAPI service around the [graphrag-doc-qa](https://github.com/2NagarjunaReddy/graphrag-doc-qa) pipeline: builds a GraphRAG index on startup and exposes it as a REST + streaming API, the shape a real retrieval service would be deployed as behind a chat application.

## Endpoints

- `GET /health` — liveness check.
- `POST /query` — `{"query": "...", "top_k": 3, "graph_hops": 1}` → ranked chunks as JSON.
- `GET /query/stream?q=...&top_k=3` — same retrieval, streamed back as Server-Sent Events word-by-word, the shape a chat UI would consume for a typing effect.

## Why a separate repo

`graphrag-doc-qa` is the retrieval library — graph, vector store, pipeline, no web framework. This repo depends on it as an installed package (`pip install git+https://github.com/2NagarjunaReddy/graphrag-doc-qa.git`) and only adds the web layer: request/response schemas, the FastAPI app, and streaming. Keeping them separate means the retrieval logic stays testable and reusable outside a web context, which is how these usually get built in practice.

## Setup

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

## Run

```bash
uvicorn graphrag_api:create_app --factory --app-dir src --reload
```

Then:

```bash
curl -X POST http://127.0.0.1:8000/query -H "Content-Type: application/json" -d "{\"query\": \"What is Milvus used for?\"}"
curl -N "http://127.0.0.1:8000/query/stream?q=What+is+GraphRAG"
```

The index is built from `data/sample_docs` at startup. Point `build_retriever()` at a different folder to serve a different corpus.

## Tests

```bash
pytest
```

Tests build a real retriever from the bundled sample docs and hit the endpoints through FastAPI's `TestClient` — no mocking of the retrieval layer.
