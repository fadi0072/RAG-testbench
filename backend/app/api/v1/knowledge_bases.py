"""Dashboard endpoints: knowledge bases, documents, web sources, config versions.
Routers stay thin; heavy work is enqueued to the worker."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.api.v1.deps import DbSession
from app.schemas.knowledge_base import (
    DocumentOut,
    KnowledgeBaseCreate,
    KnowledgeBaseOut,
    RagConfigIn,
    RagConfigOut,
    WebSourceCreate,
)

router = APIRouter(prefix="/knowledge-bases", tags=["knowledge-bases"])

_TODO = HTTPException(status.HTTP_501_NOT_IMPLEMENTED, "planned; see README roadmap")


@router.post("", response_model=KnowledgeBaseOut, status_code=201)
def create_kb(body: KnowledgeBaseCreate, db: DbSession) -> KnowledgeBaseOut:
    raise _TODO  # milestone 1: insert KB + default RagConfig v1, set active_config_id


@router.post("/{kb_id}/documents", response_model=list[DocumentOut], status_code=202)
async def upload_documents(
    kb_id: UUID, db: DbSession, files: Annotated[list[UploadFile], File()]
) -> list[DocumentOut]:
    raise _TODO  # milestone 1-2: save file, content_hash dedup (409), insert queued, enqueue


@router.post("/{kb_id}/web-sources", response_model=list[DocumentOut], status_code=202)
def add_web_source(kb_id: UUID, body: WebSourceCreate, db: DbSession) -> list[DocumentOut]:
    raise _TODO  # milestone 2


@router.get("/{kb_id}/documents", response_model=list[DocumentOut])
def list_documents(kb_id: UUID, db: DbSession) -> list[DocumentOut]:
    raise _TODO  # milestone 2


@router.put("/{kb_id}/config", response_model=RagConfigOut)
def save_config(kb_id: UUID, body: RagConfigIn, db: DbSession) -> RagConfigOut:
    raise _TODO  # milestone 3: insert version = max+1; re-index if chunking/embedding changed
