# Day 19/20 final acceptance matrix

**Evidence snapshot:** 2026-12-17  
**Status definitions:** PASS = directly supported by completed evidence;
PARTIAL = some evidence exists but a requirement or assurance remains;
FAIL = explicitly failed validation; NOT TESTED = no evidence sufficient to
judge. This matrix is not reviewer approval.

## Day 19 midpoint criteria

| Requirement | Status | Evidence / gap |
|---|---|---|
| Signed-off problem specification | PARTIAL | Problem specification exists but is marked Draft – Pending Review; no reviewer sign-off found. |
| Success metrics and risk assessment | PARTIAL | Both documents exist with measurable targets and risks, but remain drafts and some goals are not measured. |
| Working end-to-end core application flow | PARTIAL | Previous evidence verifies admin login, upload, indexing, cited answer, and employee denial. Full employee ticket creation/tracking browser evidence is not included in this verification. |
| RAG pipeline with citations | PASS | Earlier live workflow and current live evaluation returned supported answers with citation metadata. |
| Structured outputs and error handling | PASS | Pydantic response models, fallback behavior, error tests; unsupported and failure cases are covered. |
| Test plan and tests started | PASS | Backend suite: 25 passed; document-management subset had 12 passing tests. |
| Security and governance risks | PASS | Risk register and security assessment prepared; open risks are disclosed. |
| Prompt injection protection | PARTIAL | System instruction separated from untrusted input; one live injection case passed. Coverage is too small to claim comprehensive protection. |
| Initial evaluation results | PASS | Latest six-case live evaluation: zero threshold failures; reported aggregate metrics and citation/unsupported/injection checks passed. These remain small, deterministic proxy checks, not broad real-world accuracy evidence. |
| Git commits or versioned milestones | PARTIAL | Two commits exist for initial setup/specifications; application feature milestones are not evidenced as commits. |
| Prompt and AI usage log | PASS | Prompt card and AI usage log are documented; historical attribution is explicitly limited. |

## Day 20 hardening criteria

| Requirement | Status | Evidence / gap |
|---|---|---|
| Close all three checkpoint actions | PARTIAL | Two reconstructed actions have technical evidence; dependency remediation remains open/blocked. |
| Backend and frontend testing | PARTIAL | Latest backend run: 25 tests passed; Ruff, compilation, and Bandit passed. `npm run build` passed. No comprehensive frontend suite or new monitoring-page browser test. |
| Security review and dependency scanning | PARTIAL | Bandit reported no findings; prior npm audit reported zero; repeated strict audit of exported locked requirements reports 9 entries across 2 packages (8 unique advisories) and exits 1. No fix versions were reported. Full-history secret scan not run. |
| Evaluation thresholds in CI | PARTIAL | CI runs retrieval-only thresholds; full live-model answer/citation/injection thresholds are not run in CI. GitHub Actions run not verified. |
| Docker deployment validation | FAIL | Compose config passes, but both API and web image build attempts fail before Dockerfile execution because containerd metadata `meta.db` is read-only. Docker logs also show disk-full indicators. The Linux lock now selects CPU-only PyTorch, but image builds remain unverified; no new Compose runtime was tested. |
| Logging, metrics, and latency monitoring | PARTIAL | Real request and admin aggregation verified; success, total/retrieval latency, and provider token availability tracked. No p95, cost estimate, or alerts. |
| README and architecture documentation | PASS | Project README and implemented-architecture document are present. |
| AI model card and prompt card | PASS | Both deliverables are present and limitations are stated. |
| AI usage log | PASS | AI use and known attribution gaps are recorded. |
| AI versus human contribution report | PARTIAL | Report prepared without invented percentages; owner/reviewer confirmation and historical attribution remain outstanding. |
| Known limitations | PASS | Limitations and unverified areas are documented. |
| Removal of secrets and sensitive information | PARTIAL | `.env` is ignored/not tracked; limited pattern scan found zero matches; no full-history dedicated secret scan. |
| Ten-minute demonstration and technical Q&A | PASS | Script and answers are prepared; actual rehearsal/presentation was not observed. |

## Rubric and training completion gates

| Gate | Status | Evidence / gap |
|---|---|---|
| Score functional correctness and quality (1–5) | NOT TESTED | No reviewer score. |
| Score appropriate AI tool usage (1–5) | NOT TESTED | No reviewer score. |
| Score specialization capability (1–5) | NOT TESTED | No reviewer score. |
| Score testing, security, and reliability (1–5) | NOT TESTED | No reviewer score. |
| Score documentation and explanation (1–5) | NOT TESTED | No reviewer score. |
| Capstone score >=75% | NOT TESTED | Cannot compute without the five authorized ratings. |
| Quizzes average >=80% | NOT TESTED | Quiz results were not supplied. |
| Every critical role skill >=3/5 | NOT TESTED | Official role-skill list and ratings were not supplied. |
| No unresolved critical security/privacy issue | PARTIAL | Python advisories are open and severity/reachability review is incomplete; no claim that the gate is satisfied. |
| Explain the application independently of AI-generated descriptions | NOT TESTED | Must be assessed by the technical reviewer/manager. |
| Before/after competency assessment and IDP | PARTIAL | Evidence template and candidate development goals prepared; official measure names and ratings are pending. |

**Overall capstone readiness:** PARTIAL. Do not claim that training has been
passed or that the project is approved for production.

## Latest verification notes

- `uv sync` and `uv lock --check`: passed.
- `uv run pytest -q`: 25 passed.
- Ruff, Python compilation, Bandit, frontend production build, and
  `docker compose config --quiet`: passed.
- Live sample-policy RAG evaluation: 6 cases, 0 threshold failures.
- Live local API `/health`: HTTP 200; Vite frontend: HTTP 200 on IPv6
  loopback. Unauthenticated AI and monitoring requests: HTTP 401.
- No administrator credentials are configured in the project `.env`, so this
  verification did not repeat an authenticated live RAG or monitoring
  request. Earlier authenticated PostgreSQL-backed results remain historical
  evidence, not a result of this rerun.
- Strict pip-audit: 9 entries / 8 unique advisory IDs, exit 1. The findings
  remain unresolved and unsuppressed.
- Docker daemon reports read-only metadata storage; no shared cache pruning,
  daemon restart, or container changes were performed.
