from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.v1.deps import DbSession, api_key_kb
from app.schemas.query import QueryRequest, QueryResponse
from app.services.query_service import answer_question

router = APIRouter(tags=["query"])


@router.post("/query", response_model=QueryResponse)
def query(
    body: QueryRequest, db: DbSession, kb_id: Annotated[UUID, Depends(api_key_kb)]
) -> QueryResponse:
    if body.kb_id != str(kb_id):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "API key is not valid for this kb_id")
    return answer_question(db, kb_id, body.question, body.config_version)
