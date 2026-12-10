"""POST /v1/query contract. The Testing Tool depends on this shape: change it only
with a new API version. tests/contract/test_query_contract.py guards it."""

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    kb_id: str
    config_version: int | None = None  # (+) pin a config for reproducible test runs


class Source(BaseModel):
    id: str
    document: str
    page: int | None
    text: str
    score: float


class QueryResponse(BaseModel):
    answer: str
    sources: list[Source]
    config_version: int
    latency_ms: int
