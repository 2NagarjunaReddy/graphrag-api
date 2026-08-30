from pydantic import BaseModel


class QueryRequest(BaseModel):
    query: str
    top_k: int = 3
    graph_hops: int = 1


class RetrievedChunkOut(BaseModel):
    chunk_id: str
    text: str
    score: float
    via_graph: bool


class QueryResponse(BaseModel):
    results: list[RetrievedChunkOut]
