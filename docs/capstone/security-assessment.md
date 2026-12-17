# Security and governance assessment

**Assessment date:** 2026-12-17  
**Status:** Partial assessment; dependency findings remain unresolved.

## Controls and observed evidence

| Area | Evidence | Assessment |
|---|---|---|
| Authentication | JWT bearer dependency verifies signature and resolves an active database user. | Implemented; automated coverage exists. |
| Authorization | Administrator dependency checks database role. Real monitoring route returned 200 for admin, 403 for employee, and 401 anonymously. Earlier document workflow also rejected employee access. | Verified for the tested routes. |
| PDF upload | Tests cover type/signature, empty/oversized/password-protected inputs, valid PDFs, indexing failure, and duplicate safety. A 10 MB limit is enforced while streaming. | Backend test evidence; recheck before production. |
| Prompt injection | Separate Gemini system instruction; question and retrieved passages are treated as untrusted; one live evaluation case passed. | Partial defense; not a security guarantee. |
| Logging privacy | AI logs omit prompt/answer text and provider error details. A monitoring API test verifies question content is not returned. | Verified by tests and a live request. |
| Secret handling | `.env` is ignored and not tracked. A repository scan found zero common key/private-key shapes while excluding environment files. | No match in this limited scan; not a full Git-history or provider secret scan. |
| Production JWT setup | Startup rejects production mode with debug enabled or an absent/default/short JWT secret. | Code and focused tests pass. |
| Static analysis | `uv run bandit -r app -q` completed with no findings. Bandit printed heuristic warnings for the OAuth `bearer` literal/no-sec annotations; these were not reported findings. | Pass for this scan. |
| Frontend dependencies | Full `npm audit --json`: 0 critical/high/moderate/low findings. | Pass for scanned npm dependency graph. |
| Python dependencies | Strict `pip-audit` against the exported locked runtime requirements found 9 entries across `chromadb==1.5.9` and `orjson==3.13.0` (8 unique advisory IDs; one duplicate). The fix-version column was empty. | Open supply-chain risk; strict audit exits 1. |

## Open dependency findings and triage

The strict audit was repeated against requirements exported from `uv.lock`.
It reported **9 findings across 2 packages**, representing **8 unique
advisories** because `PYSEC-2026-311` appears twice. The pinned versions are
compatible with Python 3.13 (the locked artifacts include CPython 3.13
support), but compatibility does not remediate these findings. The latest
PyPI releases checked were still
[`chromadb==1.5.9`](https://pypi.org/project/chromadb/1.5.9/) and
[`orjson==3.13.0`](https://pypi.org/project/orjson/3.13.0/); no fixed release
was available for either package. The `pip-audit` fix-version column was
blank for every finding. `PYSEC-2026-4406` mentions an upstream code commit,
but no fixed PyPI release was available.

| Package/version | Advisory | Affected versions in OSV | Reported issue |
|---|---|---|---|
| `chromadb==1.5.9` | [PYSEC-2026-311](https://osv.dev/vulnerability/PYSEC-2026-311) (listed twice by audit) | `1.0.0` through `1.5.9`, inclusive. | Pre-auth code injection through the Chroma server collection API when a malicious model repository is used with `trust_remote_code=true`. |
| `chromadb==1.5.9` | [PYSEC-2026-3813](https://osv.dev/vulnerability/PYSEC-2026-3813) | `0.4.17` through `1.5.9`, inclusive. | Authenticated cross-tenant read, write, update, and delete authorization weakness. |
| `chromadb==1.5.9` | [PYSEC-2026-3814](https://osv.dev/vulnerability/PYSEC-2026-3814) | `0.4.17` through `1.5.9`, inclusive. | Code injection requiring collection-update permission and `trust_remote_code=true`. |
| `chromadb==1.5.9` | [PYSEC-2026-3815](https://osv.dev/vulnerability/PYSEC-2026-3815) | `0.5.0` through `1.5.9`, inclusive. | SimpleRBAC permission scope does not bind tenant, database, and collection. |
| `orjson==3.13.0` | [PYSEC-2026-4403](https://osv.dev/vulnerability/PYSEC-2026-4403) | `2.0.10` through `3.13.0`, inclusive. | Hash-collision key substitution in `loads()`, which can affect authorization decisions that depend on parsed keys. |
| `orjson==3.13.0` | [PYSEC-2026-4404](https://osv.dev/vulnerability/PYSEC-2026-4404) | OSV lists `3.12.0` and `3.13.0` as affected. | Heap buffer overflow in `dumps()` for sequences of strings followed by numbers. |
| `orjson==3.13.0` | [PYSEC-2026-4405](https://osv.dev/vulnerability/PYSEC-2026-4405) | `3.5.0` through `3.13.0`, inclusive. | Use-after-free in `loads()` with released memoryviews. |
| `orjson==3.13.0` | [PYSEC-2026-4406](https://osv.dev/vulnerability/PYSEC-2026-4406) | `3.10.6` through `3.13.0` on all platforms; selected `3.8.x` wheels are also affected. | Heap buffer overflow in `dumps()` for nested arrays. |

The application uses ChromaDB's local `PersistentClient` and Compose has no
Chroma server service. This reduces direct exposure to server-endpoint
attack paths but is not proof that the vulnerable code is unreachable. The
application does not directly import `orjson`; it remains in the transitive
dependency graph, and its exposure has not been demonstrated to be
unreachable. Do not suppress these findings or claim that there are no
critical vulnerabilities until an authorized reviewer completes severity,
reachability, and mitigation review.

For the separate Docker installation issue, the Linux lock now selects
CPU-only PyTorch (`2.16.0+cpu`); non-Linux development retains its existing
`2.15.0` resolution. The CPU-only Sentence Transformers path was exercised
locally and produced finite 384-dimensional embeddings. This removes the
Linux CUDA/NVIDIA dependency stack from the lock but does not remediate the
ChromaDB or orjson advisories, and the Docker image could not be rebuilt to
validate the container path.

## Threat register

| Threat | Existing mitigation | Remaining risk / action |
|---|---|---|
| Employee crosses role boundary | JWT user lookup and role dependency; live 401/403 checks. | Extend route-by-route authorization tests and add browser checks. |
| Malicious or malformed PDF | Admin-only access, extension/type/signature/size/PDF parsing checks, status tracking and partial-index cleanup. | Add malware scanning and operational quarantine before real sensitive documents. |
| Prompt injection / retrieved instructions | System instruction separated from untrusted content; evidence-only fallback and one injection evaluation. | Add adversarial and indirect-injection suites; model instructions cannot guarantee isolation. |
| Hallucinated policy | Similarity filter, evidence-constrained prompt, citations, fixed no-evidence fallback. | Human verification remains required; expand independent evaluation. |
| Secret committed or logged | `.env` ignore, no prompt/answer logging, limited shape scan. | Run a dedicated secret scanner over full Git history and rotate any exposed credentials. |
| Vulnerable dependencies | Locked dependencies and strict `pip-audit` CI step. | Nine audit entries (eight unique advisories) remain unresolved with no fixed package releases reported; the strict audit exits 1. |
| Unauthorized AI telemetry access | Admin-only route; live admin/employee/anonymous status checks. | Browser-level test and monitoring retention/access policy still needed. |
| Excessive model cost or latency | Provider tokens recorded when present; total and retrieval duration recorded. | Cost is not estimated; p95, budget alerts, rate limits, and load tests are absent. |

## Governance and privacy

Use only approved, non-sensitive policy documents in the current pilot.
Questions and retrieved passages are sent to the configured external model
provider. AI logs retain user ID, model identifier, timing, outcome, and
available token counts; retention and deletion policies are not yet defined.
The assistant is informational and must not make employment or leave
decisions.

## Required follow-up

1. Map each Python advisory to its official affected-version range and
   reachable code path; upgrade or document an approved mitigation.
2. Run a full-history secret scan and review GitHub Actions results.
3. Add browser-level admin/employee access tests and broader injection cases.
4. Define retention, p95 monitoring, AI budget limits, and incident ownership.

This assessment does not assert that the project has no unresolved critical
security or privacy issue.
