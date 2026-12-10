# Architecture

This file maps the design in [Documents/RAG Dashboard Technical Design.pdf](Documents/RAG%20Dashboard%20Technical%20Design.pdf) onto the code layout. Read the README for the product view; this file covers where each part lives and the rules that keep it testable.

## System overview

```mermaid
flowchart LR
    subgraph Clients
        UI[Next.js dashboard<br/>frontend/]
        EXT[Testing Tool / other services]
    end

    UI -->|JWT| API
    EXT -->|API key| API

    subgraph Backend["backend/ (one Python codebase, two processes)"]
        API[FastAPI app<br/>app/main.py]
        W[arq worker<br/>app/workers/worker.py]
    end

    API -->|enqueue ingest job| R[(Redis)]
    R --> W
    API <--> DB[(PostgreSQL + pgvector)]
    W --> DB
    API -.traces.-> LF[Langfuse]
    W -.traces.-> LF
    API --> LLM[LLM provider<br/>hosted / EU / Ollama]
```

| Process | Command | Does |
|---|---|---|
| `api` | `uvicorn app.main:app` | HTTP endpoints, query pipeline (retrieve → rerank → generate) |
| `worker` | `arq app.workers.worker.WorkerSettings` | Ingestion pipeline (parse → chunk → embed → store) |
| `db` | `pgvector/pgvector:pg16` | Documents, chunks, vectors, configs, query logs, API keys |
| `redis` | `redis:7` | Job queue only |
| Langfuse | Langfuse Cloud (EU) or self-hosted | Traces for every pipeline stage |
| `web` | `next dev` | Dashboard: knowledge bases, upload, settings, chat |

## Backend layout

```
backend/app/
├── main.py                 FastAPI app factory, router registration
├── core/                   Cross-cutting: settings, DB session, security, tracing
├── models/                 SQLAlchemy tables (the six tables from the design)
├── schemas/                Pydantic request/response models: the public contract
├── api/v1/                 HTTP routers, thin: validate, call a service, return a schema
├── services/               Use cases that combine the stages (query, ingest)
├── ingestion/              parsers/ (pdf, web), chunking, embedding
├── retrieval/              vector search, keyword search, RRF fusion, reranker
├── generation/             LLM client interface, prompt building, citation mapping
└── workers/                arq job definitions
```

### Dependency rule

`api → services → (ingestion | retrieval | generation) → models/core`

- Routers never call the database or a model directly.
- Pipeline stages are **pure functions or small classes behind an interface** (`Embedder`, `Reranker`, `LLMClient`). Each can be unit-tested with no network, and swapped through the saved config.
- Nothing reads a model name from code. Every stage gets its settings from a `RagConfig` row.

## Request flows

**Ingestion** (`POST /v1/knowledge-bases/{id}/documents`)
1. API stores the file, computes `content_hash`, and returns `409` if that hash already exists in the KB.
2. API inserts `documents` with `status=queued` and enqueues `ingest_document(document_id)`.
3. Worker: `processing` → parse → chunk (using the KB's active config) → embed in batches → insert `chunks` → `ready`. Any exception sets `failed` with `error`.
4. The job is idempotent: it deletes the document's existing chunks before inserting, so a retry is safe.

**Query** (`POST /v1/query`)
1. Resolve the API key to a `kb_id`, then load the active `rag_configs` row.
2. Retrieve: vector top-N + full-text top-N, merged with Reciprocal Rank Fusion.
3. Rerank to `top_k` if `rerank=true`.
4. If the best score is below the threshold, answer "I don't know" without calling the LLM.
5. Generate using a grounded prompt with numbered chunks, then map `[n]` back to chunk ids.
6. Log to `queries` with `config_id`, `latency_ms` and `tokens`; send the trace to Langfuse.
7. Return `QueryResponse` (answer + sources + `config_version` + `latency_ms`).

## Decisions and open points for review

| # | Topic | Proposal | Why it matters |
|---|---|---|---|
| 1 | **Chunks vs config versions** | Add `config_id` to `chunks`. Changing `chunk_size`, `chunk_overlap` or `embedding_model` creates a new index; the old one stays until the new one is `ready`. | The design versions `chunk_size` but `chunks` has no link to a version, so a test run cannot prove which chunking produced an answer. |
| 2 | **Vector dimension** | Fix the dimension per deployment (bge-m3 = 1024). Changing to a model with another dimension needs a migration and a re-index. | A pgvector column has one fixed dimension. |
| 3 | **Active config** | `knowledge_bases.active_config_id`. `/v1/query` accepts an optional `config_version` so the Testing Tool can pin a version. | Makes test runs reproducible. |
| 4 | **Determinism** | `temperature` lives in `rag_configs`, with a default of `0`. | The Testing Tool needs repeatable output. |
| 5 | **File storage** | Local folder `./storage` in v1, behind a small interface (S3/MinIO later). | Keeps the original PDF for re-indexing. |
| 6 | **Auth** | API key in the `Authorization: Bearer` header, stored as HMAC-SHA-256 with a server-side pepper. JWT for the dashboard. | The design asks for hashed keys only. |
| 7 | **Embeddings at query time** | The API process uses the same embedder as the worker. Start with a hosted embedding API and move to self-hosted bge-m3 later. | Avoids shipping a 2 GB model in the API image on day one. |

## Testing strategy

| Layer | Folder | Needs | Examples |
|---|---|---|---|
| Unit | `tests/unit` | Python only | chunking, RRF, citation mapping, API key hashing |
| Contract | `tests/contract` | Python only | `QueryResponse` JSON shape, which the Testing Tool depends on |
| Integration | `tests/integration` | Docker (Postgres + Redis) | ingest a PDF end to end, hybrid SQL, dedup by hash |
| Evaluation | `evals/` | Running stack + LLM key | golden questions over the demo dataset: retrieval hit rate, groundedness |

LLM, embedder and reranker get fake implementations in tests, so unit and integration tests never call a paid API.
