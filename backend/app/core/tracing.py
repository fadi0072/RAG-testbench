"""Langfuse wrapper. Returns a no-op tracer when keys are not configured,
so local runs and tests never need Langfuse."""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from app.core.config import get_settings


@contextmanager
def span(name: str, **attributes: Any) -> Iterator[dict[str, Any]]:
    """Usage: `with span("retrieve", top_k=8) as s: s["output"] = ...`"""
    record: dict[str, Any] = {"name": name, **attributes}
    yield record
    settings = get_settings()
    if settings.langfuse_public_key:
        # TODO(milestone 4): send `record` to Langfuse as a span on the current trace.
        pass
