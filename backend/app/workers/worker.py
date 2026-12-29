"""arq worker: runs ingestion outside the request. Start with
`arq app.workers.worker.WorkerSettings`."""

from typing import Any, ClassVar

from arq.connections import RedisSettings

from app.core.config import get_settings


async def ingest_document(ctx: dict[str, Any], document_id: str) -> None:
    """Idempotent: safe to retry. Steps:
    1. load Document + KB active RagConfig; set status=processing
    2. parse_pdf / fetch_page → pages
    3. chunk_pages(pages, cfg.chunk_size, cfg.chunk_overlap)
    4. embed in batches with get_embedder(cfg.embedding_model)
    5. delete existing chunks for (document_id, config_id), insert new ones
    6. status=ready, or status=failed + error on any exception
    """
    raise NotImplementedError("ingestion job: milestone 1-2")


class WorkerSettings:
    functions: ClassVar[list[Any]] = [ingest_document]
    redis_settings = RedisSettings.from_dsn(get_settings().redis_url)
    max_tries = 3
    job_timeout = 600
