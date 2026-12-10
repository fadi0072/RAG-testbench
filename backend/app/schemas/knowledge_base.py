from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, HttpUrl, model_validator

DocumentStatus = Literal["queued", "processing", "ready", "failed"]


class KnowledgeBaseCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    language: Literal["de", "en"]
    description: str | None = None


class KnowledgeBaseOut(KnowledgeBaseCreate):
    id: UUID


class DocumentOut(BaseModel):
    id: UUID
    source_type: Literal["pdf", "web"]
    source_uri: str
    title: str | None
    status: DocumentStatus
    error: str | None


class WebSourceCreate(BaseModel):
    url: HttpUrl
    crawl_depth: int = Field(default=0, ge=0, le=3)
    include_patterns: list[str] = []
    exclude_patterns: list[str] = []


class RagConfigIn(BaseModel):
    chunk_size: int = Field(default=512, ge=64, le=4096)
    chunk_overlap: int = Field(default=64, ge=0)
    top_k: int = Field(default=5, ge=1, le=50)
    rerank: bool = False
    llm_model: str
    embedding_model: str
    system_prompt: str
    temperature: float = Field(default=0.0, ge=0.0, le=2.0)

    @model_validator(mode="after")
    def overlap_smaller_than_size(self) -> "RagConfigIn":
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size")
        return self


class RagConfigOut(RagConfigIn):
    id: UUID
    version: int
