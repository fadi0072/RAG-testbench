"""Shared FastAPI dependencies: DB session and API-key auth."""

from typing import Annotated
from uuid import UUID

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.db import get_session
from app.core.security import hash_api_key
from app.models.tables import ApiKey

DbSession = Annotated[Session, Depends(get_session)]


def api_key_kb(db: DbSession, authorization: Annotated[str | None, Header()] = None) -> UUID:
    """Resolve `Authorization: Bearer <key>` to the knowledge base it grants access to."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "missing API key")
    hashed = hash_api_key(authorization.removeprefix("Bearer "), get_settings().api_key_pepper)
    key = db.scalar(select(ApiKey).where(ApiKey.hashed_key == hashed, ApiKey.revoked_at.is_(None)))
    if key is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid API key")
    return key.kb_id


# TODO(milestone 4): `dashboard_user` dependency validating the JWT for dashboard routes.
