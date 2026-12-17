# Employee Support Hub: Implemented Architecture

**Evidence snapshot:** 2026-12-17  
**Status:** Implementation description; reviewer approval pending.

## Components and trust boundaries

```text
Browser (React / TypeScript)
  | REST requests; bearer JWT
  v
FastAPI
  |-- authentication and role dependencies
  |-- tickets / document upload / AI question routes
  |-- PostgreSQL: users, tickets, documents, AI request logs
  |-- local ChromaDB PersistentClient: policy chunks and vectors
  `-- Google GenAI SDK -> configured Gemini model
```

The browser is an untrusted client. FastAPI verifies JWT signatures, resolves
the active database user, and applies administrator checks to document and
monitoring routes. PostgreSQL stores relational data. Policy vectors are kept
in a persistent local ChromaDB collection; ChromaDB is not a separate Compose
service.

## Policy ingestion

1. An administrator submits a PDF and title.
2. The API checks extension, accepted content type, PDF signature, size (10 MB
   maximum), parseability, page count, and encryption status.
3. Extracted page text is split into numbered sections when headings match the
   `N. Heading` format. A section becomes overlapping chunks of 120 words with
   a 25-word overlap.
4. `sentence-transformers/all-MiniLM-L6-v2` creates normalized embeddings.
5. ChromaDB stores chunk text, source, page, section, and document metadata.
   The relational document record is updated to `processed`; indexing failure
   records `failed` and attempts cleanup of partial vectors.

## Question answering

1. An authenticated user submits a question (3–1000 characters).
2. The same embedding model encodes the query; ChromaDB performs cosine
   retrieval with `top_k=5`.
3. Results farther than the configured distance threshold (default 0.40) are
   discarded. Only passages within 0.02 of the closest remaining distance are
   sent as evidence.
4. A separate Gemini system instruction says to treat both evidence and the
   employee question as untrusted content, avoid outside knowledge, and abstain
   when evidence is insufficient.
5. The API returns a Pydantic-validated answer, support flag, and citations
   containing source, section, and page. If no relevant evidence is found, it
   returns the fixed fallback without calling the model.

Prompt instructions and similarity thresholds are defense-in-depth, not a
guarantee against model errors or prompt injection.

## Relational data and monitoring

PostgreSQL stores user, ticket, document metadata, and AI request log records.
AI logs contain user ID, request category, model identifier, success/failure,
total latency, retrieval latency, and provider prompt/completion token counts
when supplied. Prompt text, answer text, and provider error details are not
stored. Cost is `NULL` because a reliable pricing table is not configured.
The admin monitoring API aggregates counts, average latencies, available
tokens, and recent requests. It does not currently calculate p95 latency.

Alembic migrations manage schema changes. Docker Compose configures PostgreSQL,
the API, and an Nginx frontend. Named volumes persist PostgreSQL, ChromaDB, and
uploaded policy files.

## Verified and unverified boundaries

- Verified earlier in the project: administrator upload, PostgreSQL document
  record, extraction/indexing, cited policy answer, and employee document
  access rejection.
- Verified in this evidence snapshot: live answer evaluation; one actual AI
  API call logged to PostgreSQL; admin monitoring returned 200, employee 403,
  anonymous 401; Compose configuration and web-image build.
- Not verified here: a clean Compose startup, API-image runtime, production
  traffic, p95/load behavior, backups/restore, and browser automation of the
  new monitoring screen.

See [deployment](deployment.md) and [security assessment](security-assessment.md)
for operational constraints.
