from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from graphrag import GraphRAGPipeline, HybridRetriever

from .schemas import QueryRequest, QueryResponse, RetrievedChunkOut

DEFAULT_DOCS_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "sample_docs"


def build_retriever(docs_dir: Path = DEFAULT_DOCS_DIR) -> HybridRetriever:
    pipeline = GraphRAGPipeline()
    pipeline.build_from_dir(docs_dir)
    return HybridRetriever(pipeline)


def create_app(retriever: HybridRetriever | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.retriever = retriever or build_retriever()
        yield

    app = FastAPI(title="graphrag-api", lifespan=lifespan)

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.post("/query", response_model=QueryResponse)
    def query(request: QueryRequest) -> QueryResponse:
        hits = app.state.retriever.retrieve(request.query, top_k=request.top_k, graph_hops=request.graph_hops)
        return QueryResponse(
            results=[
                RetrievedChunkOut(chunk_id=h.chunk_id, text=h.text, score=h.score, via_graph=h.via_graph)
                for h in hits
            ]
        )

    @app.get("/query/stream")
    def query_stream(q: str, top_k: int = 3):
        def event_source():
            hits = app.state.retriever.retrieve(q, top_k=top_k)
            for hit in hits:
                for word in hit.text.split(" "):
                    yield f"data: {word}\n\n"
                yield "event: chunk_done\ndata: \n\n"
            yield "event: done\ndata: \n\n"

        return StreamingResponse(event_source(), media_type="text/event-stream")

    return app
