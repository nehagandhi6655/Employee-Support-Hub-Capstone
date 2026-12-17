# Deployment instructions

**Status:** Instructions prepared; full deployment has not been validated.

## Prerequisites

- Docker Engine with Docker Compose v2.
- A PostgreSQL configuration and a Gemini API key/model for live AI answers.
- A unique production JWT secret of at least 32 characters.
- Available ports 5433, 8000, and 5173 (or adjusted Compose mappings).

Do not start this Compose project until checking that its fixed container names
and ports do not conflict with existing training containers. Do not stop or
replace any Day18 container to make room.

## Configure

In the repository root, copy `.env.example` to `.env`, then edit the local
file. Never commit or share it. Generate a secret locally, for example:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Set `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `DATABASE_URL`,
`JWT_SECRET_KEY`, `GEMINI_API_KEY`, `GEMINI_MODEL`, and
`CORS_ALLOWED_ORIGINS`. For production, Compose sets `APP_ENV=production` and
`DEBUG=false`; API startup rejects a weak/default JWT secret or debug mode.
The web bundle's API URL is a build-time setting (`VITE_API_URL`).

## Build and start

Only after verifying there is no conflicting container:

```powershell
docker compose config --quiet
docker compose build api web
docker compose up -d
docker compose ps
```

The API container runs Alembic migrations before starting Uvicorn. PostgreSQL,
uploaded PDFs, and ChromaDB use named volumes. The API health check is
`/health`; the web service is exposed on host port 5173. Do not paste Compose
configuration output if it contains expanded environment values.

## Verify and operate

1. Confirm all three services are healthy with `docker compose ps`.
2. Open `http://localhost:5173` and verify login with pre-provisioned accounts.
3. Check `http://localhost:8000/health` and `http://localhost:8000/docs`.
4. Verify an administrator upload, document status, cited answer, and employee
   access denial.
5. Review the administrator AI monitoring page. Token totals may be absent and
   cost remains unavailable unless provider usage/pricing is configured.
6. Use `docker compose logs api` for operational diagnostics; do not share
   logs without checking them for sensitive configuration.

Back up PostgreSQL and the ChromaDB/upload volumes before upgrades. Define
retention, backup encryption, restore testing, and access controls before
using real employee data.

## Validation status

Compose configuration passed and the web image built. The API image build
failed in this environment because BuildKit encountered a read-only filesystem
while installing a very large CUDA-enabled PyTorch dependency set; only about
1 MB was free on the Docker host volume at the failure point. The API image
was not successfully produced, and no new service was started. Do not treat
these instructions as proof of deployment readiness.
