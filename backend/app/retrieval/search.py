"""Vector and keyword search in Postgres. Both are filtered to one KB and one
config (index) version."""

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.orm import Session


@dataclass(frozen=True)
class Hit:
    chunk_id: UUID
    score: float


# HNSW index on chunks.embedding (vector_cosine_ops) is created in the migration.
VECTOR_SQL = text("""
    SELECT id, 1 - (embedding <=> CAST(:qvec AS vector)) AS score
    FROM chunks WHERE kb_id = :kb AND config_id = :cfg
    ORDER BY embedding <=> CAST(:qvec AS vector) LIMIT :n
""")

# 'simple' config works for DE and EN; switch per-KB to 'german'/'english' for stemming.
KEYWORD_SQL = text("""
    SELECT id, ts_rank_cd(tsv, q) AS score
    FROM chunks, websearch_to_tsquery('simple', :question) q
    WHERE kb_id = :kb AND config_id = :cfg AND tsv @@ q
    ORDER BY score DESC LIMIT :n
""")


def vector_search(s: Session, kb: UUID, cfg: UUID, qvec: list[float], n: int) -> list[Hit]:
    rows = s.execute(VECTOR_SQL, {"kb": kb, "cfg": cfg, "qvec": str(qvec), "n": n})
    return [Hit(r.id, float(r.score)) for r in rows]


def keyword_search(s: Session, kb: UUID, cfg: UUID, question: str, n: int) -> list[Hit]:
    rows = s.execute(KEYWORD_SQL, {"kb": kb, "cfg": cfg, "question": question, "n": n})
    return [Hit(r.id, float(r.score)) for r in rows]
