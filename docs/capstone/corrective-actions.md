# Day 19 corrective actions and Day 20 disposition

These actions are reconstructed from the available project evidence on
2026-12-17; no contemporaneous Day 19 action register or reviewer assignment
was found. Owners below are functional roles, not named people.

| # | Corrective action | Owner | Completion criterion | Day 20 disposition |
|---|---|---|---|---|
| 1 | Establish measurable RAG evaluation and strengthen injection handling. | AI/backend developer; reviewer validates thresholds. | Versioned supported/unsupported/injection dataset, automated evaluator and tests, injection guardrail, declared thresholds, and a recorded run meeting them. | **CLOSED (technical evidence):** six-case live run scored 1.00 on every reported metric with zero threshold failures; focused injection and unsupported-fallback tests pass. CI enforces retrieval-only thresholds. Full LLM evaluation is not run in CI. |
| 2 | Add privacy-conscious AI request monitoring and administrator visibility. | Backend and frontend developer. | Persist success/failure, latency, retrieval duration, provider token usage when available; admin-only aggregate endpoint and page; verify administrator access and employee/anonymous denial. | **CLOSED (backend evidence):** real PostgreSQL-backed AI request returned HTTP 200; monitoring returned 200 for admin, 403 for employee, 401 anonymously; success, latency, retrieval time, and provider token availability were recorded. New page browser test remains outstanding. |
| 3 | Resolve or formally mitigate Python dependency advisories. | Dependency/security owner; technical reviewer accepts any mitigation. | Strict dependency audit has no unreviewed applicable findings, or each finding has an evidenced reachability analysis, approved mitigation, owner, and review record; CI result is reviewed. | **OPEN / UNRESOLVED:** repeated strict audit of the exact `uv.lock` export exited 1 with 9 entries across `chromadb==1.5.9` and `orjson==3.13.0` (8 unique IDs; `PYSEC-2026-311` is duplicated). No fix versions were reported, and no package upgrade was made. Findings were not suppressed. Authoritative severity/reachability review and a safe update or reviewer-approved mitigation are still required. |

Day 20 does not satisfy the requirement to close all three actions because
Action 3 remains unresolved. The CPU-only PyTorch lock change addresses the
previous CUDA dependency footprint, not these advisories.
