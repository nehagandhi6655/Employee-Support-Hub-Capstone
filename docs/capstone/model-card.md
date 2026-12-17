# Model card: Employee Support Hub policy assistant

**Prepared:** 2026-12-17  
**Review status:** Draft for technical reviewer.

## Model and system

- **Generation provider:** Gemini through the Google GenAI SDK.
- **Exact generation model:** Selected by `GEMINI_MODEL` at runtime; the
  deployment value is intentionally not reproduced here.
- **Embedding model:** `sentence-transformers/all-MiniLM-L6-v2`, configured by
  `EMBEDDING_MODEL`.
- **Retrieval:** ChromaDB local persistent collection using cosine distance,
  top five candidates, default distance threshold 0.40, and a 0.02 near-best
  margin.
- **Fine-tuning:** None. This system retrieves approved policy passages at
  question time.

## Intended use

The assistant provides informational answers to employee questions using
administrator-uploaded policy PDFs. It returns source, section, and page
citations and abstains when its retrieval threshold rejects the available
evidence. It is not an authoritative HR decision-maker.

## Inputs and outputs

Inputs include the employee question and retrieved policy passages. These are
sent to the configured external generation provider. The API returns answer
text, a `supported` boolean, and zero or more citations validated by Pydantic.
Request logs record timing and provider usage metadata but intentionally omit
question and answer text.

## Evaluation evidence

Six fixed test cases (five supported questions, one unsupported question,
including one injection case) were evaluated against the checked-in sample
leave policy. Every reported metric scored 1.00 and all declared thresholds
passed in the recorded live run. This small, single-document lexical evaluation
is a regression signal, not a statistically reliable quality or safety
guarantee. See [RAG evaluation report](rag-evaluation-report.md).

## Known limitations and risks

- Model answers can still be wrong, incomplete, or overconfident.
- The evaluation set is small, narrow, and uses lexical expected-fact checks.
- Results depend on document quality, section headings, chunking, and distance
  thresholds.
- Prompt injection defenses are instructions plus one evaluated adversarial
  question, not a complete security boundary.
- Provider availability, model behavior, token reporting, and latency are
  external dependencies.
- No monetary cost is reported; no price assumption is configured.
- The model and embedding identifiers and their versions need controlled
  versioning for reproducibility.
- No confidential employee records should be uploaded or included in prompts.

## Human oversight

Employees should verify consequential policy answers against the cited source
and contact HR for ambiguity. Administrators remain responsible for approving
uploaded documents. The assistant does not approve leave, change payroll, or
make employment decisions.
