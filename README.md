# RAG Testbench

[![CI](https://github.com/fadi0072/RAG-testbench/actions/workflows/ci.yml/badge.svg)](https://github.com/fadi0072/RAG-testbench/actions/workflows/ci.yml)

A transparent, configurable **Retrieval-Augmented Generation (RAG)** platform that turns PDFs and web pages into a chatbot that answers with **cited sources**, exposed through a single, stable query API.

Every stage of the pipeline (parsing, chunking, embedding, retrieval, reranking, generation) is visible, configurable and versioned. That makes the system a reliable **test bench** for measuring how each setting affects answer quality, hallucination and prompt-injection resistance.

> **Status:** in active development. See the [Roadmap](#roadmap) for progress. The full design is in [RAG Dashboard Technical Design.pdf](Documents/RAG%20Dashboard%20Technical%20Design.pdf); the code layout is in [ARCHITECTURE.md](ARCHITECTURE.md).

---

## Why this project

- **Grounded answers you can verify.** The API always returns the exact chunks used to produce an answer, so groundedness can be checked automatically rather than guessed.
- **Built for evaluation.** Every query is logged with the config version it ran against, so quality can be compared across chunk sizes, top-k values, models and prompts.
- **Multilingual by design.** Targets German and English documents, with multilingual embeddings and rerankers. The demo use case is an *HR policy assistant* built on synthetic German company documents.
- **No framework lock-in.** The pipeline is written from small, focused libraries instead of LangChain or LlamaIndex, so each step is understandable and debuggable.

## Features

| Feature | Input | Output |
|---|---|---|
| **Knowledge base** | Name, language (DE/EN), description | An empty collection to fill |
| **PDF upload** | One or more PDFs | Parsed text, chunks and embeddings, with status per file (`queued`, `processing`, `ready`, `failed`) |
| **Web source** | URL, crawl depth, include/exclude patterns | Scraped pages stored as documents, processed by the same pipeline as PDFs |
| **Settings** | Chunk size and overlap, top-k, model, system prompt, reranker on/off | A saved, **versioned** config that test runs can reference |
| **Chat** | A question | Answer with numbered citations; click a citation to see the exact chunk |
| **Query API** | `POST /v1/query` with a question and an API key | JSON with the answer **and** the retrieved chunks |

## Architecture

Two pipelines share one database: **ingestion** runs in the background whenever a document is added, and the **query** pipeline runs on every question.

```mermaid
flowchart LR
    subgraph Ingestion["Ingestion (background job, once per document)"]
        S[Sources<br/>PDF upload, URLs] --> P[Parse<br/>PDF text, web text]
        P --> C[Chunk<br/>size + overlap]
        C --> E[Embed<br/>multilingual model]
    end

    E -->|store vectors| DB[(PostgreSQL + pgvector<br/>documents, chunks, vectors,<br/>configs, query logs)]

    subgraph Query["Query (every request from chat or API)"]
        Q[Chat / API<br/>question in] --> R[Retrieve<br/>vector + keyword]
        R --> RR[Rerank<br/>cross-encoder]
        RR --> G[Generate<br/>grounded prompt]
        G --> A[Answer<br/>text + chunks]
    end

    DB -->|top-k chunks| R
```

Each stage is traced in **Langfuse**, so a bad answer can be traced back to the chunk, retrieval score or prompt that caused it.

## Tech stack

| Layer | Choice | Why |
|---|---|---|
| Backend API | Python, FastAPI, Pydantic | Python-first AI ecosystem; typed request/response models |
| Frontend | Next.js (React), TypeScript, Tailwind, shadcn/ui | Fast to build a clean admin dashboard |
| Database + vectors | PostgreSQL + pgvector | One store for documents, chunks, vectors and configs; SQL joins; easy backups |
| Keyword search | PostgreSQL full-text search | Hybrid search (keywords + vectors) with no extra service |
| Background jobs | Redis + arq (or Celery) | Parsing and embedding never run inside the request |
| PDF parsing | PyMuPDF; Docling / Unstructured for tables and scans | Good German text extraction with an upgrade path for complex layouts |
| Web scraping | httpx + trafilatura; Playwright for JS-heavy sites | Clean main-text extraction without menus and footers |
| Embeddings | Multilingual model, e.g. BAAI `bge-m3` | Strong German and English retrieval |
| Reranker | Cross-encoder, e.g. `bge-reranker-v2-m3` | Largest single quality gain after basic retrieval |
| LLM | Provider-agnostic client, with an EU-hosted option; Ollama for offline use | Control over where data is processed |
| Tracing | Langfuse (self-hostable) | Every retrieval and prompt is inspectable |
| Auth | Hashed API keys for the query endpoint; JWT login for the dashboard | Simple and sufficient for an internal tool |
| Infra | Docker Compose locally; EU-hosted VM / managed Postgres | Low cost, EU data residency |

Model names, embedding model and prompt version live in the saved config, never hard-coded.

## Data model

| Table | Key columns |
|---|---|
| `knowledge_bases` | `id`, `name`, `language`, `created_at` |
| `documents` | `id`, `kb_id`, `source_type` (pdf, web), `source_uri`, `title`, `content_hash`, `status`, `error`, `created_at` |
| `chunks` | `id`, `document_id`, `kb_id`, `ordinal`, `text`, `page`, `token_count`, `embedding` (vector), `tsv` (full-text index) |
| `rag_configs` | `id`, `kb_id`, `version`, `chunk_size`, `chunk_overlap`, `top_k`, `rerank`, `llm_model`, `embedding_model`, `system_prompt` |
| `queries` | `id`, `kb_id`, `config_id`, `question`, `answer`, `retrieved_chunk_ids`, `latency_ms`, `tokens`, `created_at` |
| `api_keys` | `id`, `kb_id`, `hashed_key`, `label`, `created_at`, `revoked_at` |

- `content_hash` skips re-ingesting unchanged files.
- Only hashed API keys are stored.
- Every query is logged with its `config_id`, enabling quality comparisons across settings.

## API

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/v1/knowledge-bases` | Create a knowledge base |
| `POST` | `/v1/knowledge-bases/{id}/documents` | Upload PDFs (multipart) |
| `POST` | `/v1/knowledge-bases/{id}/web-sources` | Add a URL to scrape |
| `GET` | `/v1/knowledge-bases/{id}/documents` | List documents and ingestion status |
| `PUT` | `/v1/knowledge-bases/{id}/config` | Save a new config version |
| `POST` | `/v1/query` | Ask a question (API key auth) |

### Query contract

The response always includes the retrieved chunks alongside the answer.

**Request**

```json
{ "question": "Wie viele Urlaubstage habe ich?", "kb_id": "hr-policy" }
```

**Response**

```json
{
  "answer": "Sie haben 30 Urlaubstage pro Jahr [1].",
  "sources": [
    {
      "id": "chk_812",
      "document": "Urlaubsrichtlinie.pdf",
      "page": 3,
      "text": "Jeder Mitarbeiter hat Anspruch auf 30 Urlaubstage...",
      "score": 0.82
    }
  ],
  "config_version": 4,
  "latency_ms": 1840
}
```

## Roadmap

- [ ] **1. Naive RAG end to end:** upload one PDF, fixed-size chunks, embeddings in pgvector, top-k retrieval, cited answers in a minimal chat page.
- [ ] **2. Ingestion pipeline:** background jobs, multiple PDFs, web scraping, per-document status, deduplication by hash, error handling for broken files.
- [ ] **3. Retrieval quality:** hybrid search (full-text + vector with RRF), reranker, page/title metadata in citations, "I don't know" behaviour when nothing relevant is retrieved, versioned settings.
- [ ] **4. API and hardening:** `POST /v1/query` with API keys, the response contract above, query logging, Langfuse tracing, Docker Compose, a German HR policy demo dataset.

**Out of scope for v1:** multi-tenant billing, fine-tuning, agents, mobile UI.

## Responsible use

- **Web scraping** respects `robots.txt` and site terms, is rate-limited, and is only used on sites you own or have permission to use.
- **Demo data** consists of public or synthetic German HR policy documents (vacation, sick leave, remote work, expenses). No real employee data is used.
- **Privacy:** API keys are hashed, and the infrastructure targets EU data residency with GDPR in mind.

## Key concepts covered

- **LLM fundamentals:** tokens and context windows, temperature/top-p and deterministic output, system vs user prompts, cost and latency.
- **Ingestion:** parsing tables, headers and scanned PDFs (OCR); fixed-size, recursive and semantic chunking; metadata for citations; deduplication and re-indexing.
- **Retrieval:** embeddings and cosine similarity, multilingual embeddings, HNSW vector indexes, BM25 vs semantic search, hybrid search with Reciprocal Rank Fusion, bi-encoder vs cross-encoder reranking, precision vs recall in top-k.
- **Generation:** grounded prompting, citation mapping, and why RAG can still hallucinate.
- **Engineering:** async job queues and idempotency, LLM tracing and observability, stable versioned API contracts, secret handling and GDPR basics.

## Author

**Fahad** · [GitHub @fadi0072](https://github.com/fadi0072)

## License

Released under the [MIT License](LICENSE).
