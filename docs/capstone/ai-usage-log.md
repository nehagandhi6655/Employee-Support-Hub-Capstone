# AI usage log

**Prepared:** 2026-12-17  
**Scope:** Evidence available in this repository and current project handoff.

| Work item | AI assistance recorded | Human ownership / verification |
|---|---|---|
| Project implementation | AI-assisted development has been used for implementation and debugging across the application. The current context specifically records help with document indexing, administrator document UI, RAG evaluation, monitoring, CI/Docker setup, hardening, and documentation. | The project owner supplied the task requirements and remains responsible for product decisions, reviewing changes, handling credentials, and obtaining technical approval. |
| RAG evaluation | AI assistance added a small dataset, deterministic evaluator, runner, tests, and CI retrieval-only check. | The project owner/reviewer must judge whether the test set and proxies are adequate; no independent human answer-rating study is evidenced. |
| AI guardrails | AI assistance separated the system instruction from untrusted question/context and added an injection test. | Human security review is still required; one injection case is not assurance. |
| AI monitoring | AI assistance implemented request logging, aggregate admin API, and dashboard. A real request was verified against PostgreSQL without printing the JWT or question. | Human review is required for retention, privacy, and cost policy. No pricing model was approved. |
| Code and documentation | AI assistance authored or edited parts of the current code, README, architecture, and capstone evidence. | The existing repository history has only two commits and the application directories are untracked at this snapshot; historical human/AI line-by-line attribution cannot be reconstructed. |

## Data handling

- No passwords, JWTs, API keys, or `.env` values are included in this log.
- Prompt and answer bodies are intentionally not persisted by application AI
  telemetry.
- The live evaluation and one real API request sent policy questions and
  retrieved sample-policy text to the configured external model provider.
- Provider token counts were captured only when returned. Monetary cost was
  not calculated because no reliable pricing schedule was configured.

This is a transparent summary of known AI assistance, not a complete audit
trail of every prior interaction. The human project owner should amend it for
work performed outside the available history.
