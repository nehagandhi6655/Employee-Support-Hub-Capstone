# Known limitations

**Snapshot date:** 2026-12-17

## Product and AI

- The RAG evaluation covers six questions on one sample policy PDF. Its
  lexical scores do not prove semantic accuracy or broad policy coverage.
- Prompt-injection evaluation has one case. Model instructions and XML-like
  delimiters are not a complete injection boundary.
- Similarity thresholds and the 0.02 near-best margin are tuned on a small
  sample and may exclude useful evidence or admit irrelevant text on other
  documents.
- PDF headings must match a simple numbered-section pattern for section-aware
  splitting; scanned/image PDFs without extractable text are not OCR-processed.
- The configured Gemini model and provider behavior may change independently
  of this repository. No model version pin or provider SLA is evidenced.
- Answers are informational; human review is required for consequential
  decisions.

## Observability and operations

- Provider token fields remain unknown when the API does not return usage
  metadata. No estimated cost is computed.
- Monitoring exposes average latency, not p95/p99, and has no budget alerts,
  rate-limit dashboard, trace IDs, or external metrics backend.
- Log retention, deletion, backup/restore, and incident-response policies are
  not defined.
- CI evaluates retrieval thresholds; live generation quality thresholds are
  not run in CI.
- The new monitoring screen has a production build and backend API evidence
  but has not received a browser automation test in this verification.

## Security and dependencies

- `pip-audit --strict` reports nine advisory findings in ChromaDB and orjson;
  no fix versions were reported. The Python dependency CI step therefore
  fails. The findings need authoritative severity and reachability review.
- A limited repository scan found no common credential-shaped strings; it did
  not scan Git history with a dedicated secret scanner.
- No full application penetration test, rate-limit test, PDF malware scan, or
  multi-user load test was performed.

## Deployment and assessment

- Compose configuration and the web image build passed, but the API image
  build failed when BuildKit ran out of writable storage during installation
  of the large CUDA-enabled PyTorch dependency set. No container startup or
  clean deployment was verified.
- The local database container was already healthy; no new Compose services
  were started or stopped.
- Problem specification sign-off, the capstone category scores, quiz average,
  role-skill ratings, reviewer approval, and independent-explanation
  assessment are not evidenced.
