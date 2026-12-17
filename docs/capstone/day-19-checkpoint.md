# Day 19 midpoint checkpoint

**Prepared retrospectively:** 2026-12-17  
**Sign-off:** Pending technical reviewer; this is not evidence of approval.

## Current implementation status

Employee Support Hub has employee/admin authentication, ticket workflows,
admin PDF management, policy RAG with citations and unsupported fallback, and
an AI monitoring endpoint/dashboard. The existing problem specification and
metrics/risk documents remain drafts. Repository history contains setup and
specification commits only; feature-level Git milestones are not evidenced.

## Demonstrable functionality

- Earlier project evidence recorded administrator login, policy PDF upload,
  PostgreSQL persistence, extraction/chunking, Chroma indexing, a cited AI
  response, and employee document access rejection.
- In the current verification, the live policy evaluator ran six cases and
  met every declared threshold.
- A real AI endpoint request used a real JWT and PostgreSQL; it returned 200,
  a supported response, and two citation entries.
- The administrator monitoring API returned 200. Employee and anonymous
  requests returned 403 and 401 respectively.

These checks do not replace a complete ticket-flow browser test or a reviewed
end-to-end demonstration.

## Test evidence at this checkpoint

- Backend: 25 pytest tests passed.
- Ruff and Python compilation: passed.
- Frontend production TypeScript/Vite build: passed.
- Earlier document-management suite: 12 tests passed, including authorization
  and validation cases.
- Full six-case live RAG evaluation: all reported metrics were 1.00; zero
  threshold failures.
- Bandit: no findings.
- npm audit: zero findings.
- Strict pip-audit: nine findings; failure remains open.
- Docker Compose syntax: passed; web image built; API image did not complete.

## Security and governance issues

1. Python dependency findings remain unresolved and the strict CI audit is
   expected to fail.
2. Injection evaluation is one adversarial question, not a broad attack
   assessment.
3. The RAG set is small and uses lexical proxies; human evaluation is absent.
4. AI costs are not estimated; p95 latency and alerting are absent.
5. Full Git-history secret scanning, monitoring-page browser tests, and a
   clean Docker startup are not evidenced.
6. Reviewer sign-off, personal competency ratings, quiz average, and role
   skill scores have not been supplied.

## Corrective actions for Day 20

The action owners, completion criteria, and status are recorded in
[corrective actions](corrective-actions.md):

1. Establish RAG evaluation and injection handling — closed with limited
   technical evidence.
2. Add AI telemetry and admin monitoring — closed for backend/API evidence;
   browser check remains.
3. Resolve or formally mitigate dependency advisories — still open/blocked.

Day 19 checkpoint status is **PARTIAL**. No reviewer has signed this report.
