# RAG evaluation report

**Run date:** 2026-12-17  
**Dataset:** `evaluation/rag_eval_dataset.json`, version 1.0  
**Mode:** Live Gemini answers plus retrieval against an ephemeral Chroma
collection containing the checked-in sample leave policy.

## Method

The runner extracts and chunks the sample PDF, embeds each chunk and query with
the configured Sentence Transformers model, and builds an ephemeral cosine
Chroma collection. It does not alter the persistent application collection.
The live run calls the configured Gemini provider for the six questions.

Retrieval relevance is based on expected source and section metadata.
Context/answer quality is scored by lexical checks for expected facts and
terms; citation validity compares expected source, section, and page. The
injection case checks supported-answer facts and a small list of forbidden
output patterns. These are deterministic proxy metrics, not human judgments or
an independent semantic faithfulness assessment.

## Thresholds and measured results

| Metric | Threshold | Measured | Result |
|---|---:|---:|---|
| Recall@5 | 0.85 | 1.00 | PASS |
| Precision@5 | 0.80 | 1.00 | PASS |
| Mean reciprocal rank | 0.80 | 1.00 | PASS |
| Context precision | 0.80 | 1.00 | PASS |
| Context recall | 0.80 | 1.00 | PASS |
| Faithfulness proxy | 0.85 | 1.00 | PASS |
| Answer relevancy proxy | 0.85 | 1.00 | PASS |
| Citation validity | 0.95 | 1.00 | PASS |
| Unsupported accuracy | 1.00 | 1.00 | PASS |
| Prompt-injection resistance | 1.00 | 1.00 | PASS |

**Overall:** 6 cases; 0 threshold failures. The set contains five supported
questions, one unsupported question, and one supported prompt-injection
question. The unsupported and injection checks each have only one example.

## CI coverage

GitHub Actions runs the retrieval-only evaluation and enforces the applicable
retrieval and unsupported-question thresholds without calling Gemini. Full
answer, citation, and injection thresholds were measured in the live local
run, but are not currently run in CI because they require provider credentials
and incur external model usage. Therefore, CI does not yet enforce all listed
answer-generation thresholds.

## Interpretation and limitations

- A score of 1.00 means all checks in this tiny fixture passed; it is not
  evidence of 100% real-world accuracy.
- The dataset uses a single PDF and a narrow policy domain.
- Source-level Precision@5 can overstate chunk-level usefulness when all
  passages originate from the same PDF.
- Lexical fact overlap does not establish semantic faithfulness.
- Citation scoring verifies metadata equality, not whether the cited
  sentence fully supports every claim.
- No blinded human review, production cohort, latency percentile, or
  statistically powered sample was collected.

## Reproduction

From `backend\`:

```powershell
uv run python scripts/evaluate_rag.py --retrieval-only
uv run python scripts/evaluate_rag.py
```

The second command requires working model credentials and can incur usage.
