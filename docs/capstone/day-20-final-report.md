# Day 20 final hardening report

**Prepared:** 2026-12-17  
**Assessment:** Technical evidence summary, not a training pass or reviewer
approval.

## Completed with evidence

- Backend test suite: **25 passed**.
- Ruff and Python compilation: **passed**.
- Frontend production build: **passed**.
- Live six-case RAG evaluation: **all declared metrics 1.00; zero threshold
  failures**. Unsupported-question and prompt-injection checks passed. These
  are small deterministic proxy measures, not a guarantee of general accuracy.
- Bandit: **no findings**.
- Full npm audit: **zero vulnerabilities**.
- Common credential-shape scan: **zero matches**; `.env` ignored and not
  tracked. The scan excluded environment files and is not a full history scan.
- Compose configuration: **passed**.
- `uv sync` and `uv lock --check`: **passed**.
- Live local API health endpoint: **HTTP 200**. Vite frontend: **HTTP 200**
  through IPv6 loopback.
- Live unauthenticated AI and monitoring routes: **HTTP 401**, as expected.
- CPU-only PyTorch compatibility: the current local Sentence Transformers
  path ran with local `torch==2.15.0+cpu` and generated finite
  384-dimensional embeddings. Linux lock resolution now uses
  `torch==2.16.0+cpu`; the Docker image path remains unverified.
- Production JWT configuration guard and tests: **passed**.
- Actual PostgreSQL-backed AI request and telemetry: **verified**; admin
  monitoring 200, employee 403, anonymous 401; token usage was returned,
  monetary cost remained unknown in the earlier integration run. This turn
  did not repeat an authenticated live request because no admin login
  credentials were configured in `.env`.

## Open or partial

- **Dependency/security blocker:** strict audit of requirements exported from
  the exact lockfile found **9 entries across 2 packages, 8 unique advisory
  IDs** (`PYSEC-2026-311` is duplicated): four ChromaDB IDs and four orjson
  IDs. The fix-version column was blank; no package upgrade was available.
  The scan was not suppressed and exited **1**. See the [security
  assessment](security-assessment.md) for advisory mechanics and reachability
  notes. The configured CI audit step is expected to fail on these findings.
- **Docker:** the original CUDA dependency issue was addressed in the Linux
  lock by selecting CPU-only PyTorch and removing the CUDA/NVIDIA dependency
  stack. CPU embedding compatibility was verified locally. However, the API
  build and the latest web rebuild both fail **before Dockerfile execution**:
  Docker cannot write the containerd metadata `meta.db` because its filesystem
  is read-only. Docker logs also show disk-full indicators; the host had about
  239 MB free on C:. `docker buildx du` showed 2.323 GB total cache
  (648.4 MB shared, 1.675 GB private); `docker system df` showed 1.629 GB
  reclaimable. A narrowly filtered cache-prune attempt reclaimed 0 B. Compose
  configuration passes, but neither image rebuild nor a clean Compose runtime
  was validated. No container was started, stopped, removed, renamed, or
  modified, and no broad cache prune or Docker restart was performed.
- **CI:** workflow configuration is present; retrieval-only thresholds are
  configured. A strict Python dependency audit is also configured and fails
  on the findings above. Full live-model answer/citation/injection thresholds
  are not run in CI. A GitHub Actions run was not verified in this assessment.
- **Frontend:** production build passed. No monitoring-page browser
  automation or full frontend test suite was run.
- **Live authenticated endpoint rerun:** API health and unauthenticated
  rejection were verified, and the live sample-policy RAG evaluation passed.
  This turn did not repeat authenticated RAG or administrator monitoring
  requests because admin credentials were absent from `.env`; prior
  PostgreSQL-backed admin/employee/anonymous results are retained as earlier
  evidence only.
- **Monitoring:** request outcome and total/retrieval latency are recorded;
  provider tokens are optional, cost is null, and p95/alerts are absent.
- **Governance:** problem-spec sign-off, rubric scores, quizzes, role
  competencies, manager assessment, and independent explanation are pending.

## Corrective actions

Two of the three reconstructed actions have technical evidence of completion;
dependency remediation remains blocked. See
[corrective actions](corrective-actions.md). Therefore, the Day 20 requirement
to close all three actions is **not met**.

## Final status

This project is demonstrable as a controlled capstone prototype but is **not
accepted as production-ready**. It does **not** establish completion of the
training program or a passing capstone score. The technical reviewer/manager
must validate the final rubric and individual assessment. The acceptance
matrix records each criterion as PASS, PARTIAL, FAIL, or NOT TESTED based on
the evidence currently available.
