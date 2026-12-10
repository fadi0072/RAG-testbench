"""Initial schema: pgvector extension, six tables, HNSW + GIN indexes.

Revision ID: 0001
"""
from alembic import op

from app.core.db import Base
from app.models import tables  # noqa: F401

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    # Snapshot of the v1 models. Later migrations must use explicit op.* calls.
    Base.metadata.create_all(op.get_bind())
    op.execute(
        "CREATE INDEX chunks_embedding_hnsw ON chunks "
        "USING hnsw (embedding vector_cosine_ops)"
    )
    op.execute("CREATE INDEX chunks_tsv_gin ON chunks USING gin (tsv)")
    op.execute("CREATE INDEX chunks_kb_config ON chunks (kb_id, config_id)")


def downgrade() -> None:
    Base.metadata.drop_all(op.get_bind())
