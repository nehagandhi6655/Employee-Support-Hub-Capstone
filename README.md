# Employee Support Hub

Employee Support Hub is a full-stack employee support application with
role-protected ticket and policy-document workflows and a retrieval-augmented
policy assistant. AI responses are informational, include document citations,
and fall back when the indexed policy evidence is insufficient.

## Features

- Employee registration and JWT login; employee and administrator roles.
- Employee ticket creation and tracking; administrator ticket management.
- Administrator-only PDF upload, validation, indexing, and document listing.
- PDF text extraction and section-aware word chunking; normalized
  `all-MiniLM-L6-v2` embeddings in a local persistent ChromaDB collection.
- Gemini-generated answers grounded in the closest policy passages, with
  section/page citations and an unsupported-question fallback.
- Administrator AI monitoring for request outcome, end-to-end latency,
  retrieval latency, and provider token counts when returned.

## Architecture

```text
React + TypeScript
        | REST / bearer JWT
        v
FastAPI --- PostgreSQL (accounts, tickets, documents, AI telemetry)
   | \
   |  +--- PDF extraction -> section chunks -> sentence-transformers
   |                                      -> persistent ChromaDB
   +------ Gemini generation <- retrieved policy evidence
```

PostgreSQL is the source of truth for relational records. ChromaDB stores
vectors separately and persists in the API data volume. User questions and
document text are passed to the configured external model provider; AI request
logs intentionally omit prompt and answer text. The application does not
currently calculate monetary AI cost.

## Technology

- Backend: Python 3.12+, FastAPI, SQLAlchemy, Alembic, PostgreSQL.
- AI: Google GenAI SDK, Gemini (configured by `GEMINI_MODEL`),
  Sentence Transformers, ChromaDB, pypdf.
- Frontend: React, TypeScript, Vite.
- Quality and delivery: pytest, Ruff, Bandit, pip-audit, npm audit, Docker
  Compose, GitHub Actions.

## Local development

Requirements: Python 3.12+, `uv`, Node.js 22+, npm, PostgreSQL, and a Gemini
API key for live generation.

1. Copy `.env.example` to `.env`. Set database credentials, a unique
   `JWT_SECRET_KEY` (at least 32 characters), the Gemini key/model, and the
   local database URL. Do not commit `.env`.
2. Start the backend from `backend\`:

   ```powershell
   uv sync --group dev
   uv run alembic upgrade head
   uv run uvicorn app.main:app --reload
   ```

3. Start the frontend from `frontend\`:

   ```powershell
   npm ci
   npm run dev
   ```

4. Open the Vite URL (normally `http://localhost:5173`). FastAPI health is at
   `http://127.0.0.1:8000/health`; API docs are at
   `http://127.0.0.1:8000/docs`.

The database URL in `.env.example` uses host port 5433 to avoid assuming that
the default PostgreSQL port is available. If using a different database,
update the URL and do not start a Compose database that conflicts with an
existing training container.

## Tests and checks

From `backend\`:

```powershell
uv run pytest -q
uv run ruff check app tests scripts/evaluate_rag.py
uv run python -m compileall app tests scripts/evaluate_rag.py
uv run python scripts/evaluate_rag.py --retrieval-only
uv run bandit -r app -q
```

From `frontend\`:

```powershell
npm run build
npm audit
```

The live RAG evaluation calls the configured model and can incur provider
usage:

```powershell
uv run python scripts/evaluate_rag.py
```

See [RAG evaluation](docs/capstone/rag-evaluation-report.md) for the actual
sample results and important evaluator limitations.

## Docker

The Compose file defines PostgreSQL, API, and Nginx frontend services. It
requires a configured `.env`; production startup rejects a weak JWT secret or
enabled debug mode. The API applies Alembic migrations during startup.
Review [deployment instructions](docs/capstone/deployment.md) and check for
existing containers before running Compose commands.

Current validation: Compose configuration passed; the web image built. The API
image build did not complete because the Docker build environment ran out of
available storage while installing the CUDA-enabled PyTorch dependency set.
No application containers were started or stopped for that build attempt.

## Project evidence and status

The evidence-backed Day 19/20 reports, demo script, model/prompt cards, threat
assessment, AI usage record, technical Q&A, and competency/IDP templates are
in the [capstone evidence index](docs/capstone/README.md). The most important
current blocker is the strict Python dependency audit: it reports nine
unresolved advisory findings in `chromadb==1.5.9` and `orjson==3.13.0`. Do not
treat this project as approved for production or claim that the training
assessment is passed.

## Existing specifications

- [Problem specification](specs/problem-spec.md) — status remains pending
  reviewer sign-off.
- [Success metrics](specs/success-metrics.md)
- [Risk assessment](specs/risk-assessment.md)
- [Architecture draft](specs/architecture.md)
- [Requirements](specs/requirements.md)
- [Acceptance criteria](specs/acceptance-criteria.md)