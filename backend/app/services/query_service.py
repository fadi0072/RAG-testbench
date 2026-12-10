"""The query pipeline: retrieve → (rerank) → generate → cite → log.
Each step is wrapped in a tracing span so a bad answer can be traced back."""

from uuid import UUID

from sqlalchemy.orm import Session

from app.schemas.query import QueryResponse


def answer_question(
    db: Session, kb_id: UUID, question: str, config_version: int | None
) -> QueryResponse:
    # TODO(milestone 1), in order:
    # 1. cfg = active RagConfig for kb_id (or the pinned config_version)
    # 2. qvec = get_embedder(cfg.embedding_model).embed([question])[0]
    # 3. hits = reciprocal_rank_fusion([vector_search(...), keyword_search(...)])  (milestone 3)
    # 4. if cfg.rerank: reorder with get_reranker()                                (milestone 3)
    # 5. if no hit above threshold: return NO_ANSWER[kb.language] with sources=[]
    # 6. completion = get_llm_client(...).complete(cfg.system_prompt,
    #        build_user_prompt(question, passages), model=cfg.llm_model,
    #        temperature=cfg.temperature)
    # 7. sources = passages in cited_indices(completion.text) order
    # 8. insert Query row (config_id, retrieved_chunk_ids, latency_ms, tokens)
    raise NotImplementedError("query pipeline: milestone 1")
