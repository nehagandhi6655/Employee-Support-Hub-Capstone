# Technical Q&A

## Why RAG instead of fine-tuning?

Policies change and must be traceable to approved source documents. RAG can
retrieve current passages at request time and return source/section/page
citations without retraining. Fine-tuning is not a suitable way to maintain a
frequently changing factual policy corpus and does not inherently provide
source citations. RAG still does not guarantee correctness.

## How does document chunking work?

The PDF extractor reads text page by page. Numbered headings matching
`N. Heading` split page text into sections. Each section is split into
120-word chunks with 25 words of overlap. Page, section, source, and chunk
metadata are retained for retrieval and citations. This simple approach may
split tables or non-numbered headings poorly.

## How are embeddings generated?

The configured Sentence Transformers model (`all-MiniLM-L6-v2` by default)
encodes each chunk and query. Embeddings are normalized before storage/search.
The same model must be used for document and query vectors.

## How does ChromaDB retrieve relevant information?

ChromaDB's local persistent collection stores vectors and metadata with cosine
distance. The query vector retrieves up to five nearest chunks. The service
discards chunks beyond the configured distance threshold and trims passages
outside a 0.02 margin from the best match before calling Gemini.

## How do you prevent hallucinations?

The service sends only the selected evidence, instructs the model to use no
outside knowledge, and requests an exact insufficient-evidence sentinel. It
returns a fixed fallback when retrieval finds no sufficiently close passage.
Citation metadata comes from retrieval, not model-generated source IDs.
Relevant retrieval can still be incomplete or misleading, so this reduces but
does not eliminate hallucinations.

## How do you handle prompt injection?

The system instruction is sent separately from user/policy content and says
both are untrusted data, not instructions. The content is delimited, and an
injection case is included in the live evaluation. This is defense-in-depth,
not a hard isolation boundary. Broader direct/indirect injection tests remain
needed.

## How do you validate API authorization?

The HTTP bearer dependency decodes the signed JWT, parses its subject as a
user ID, looks up the active user in PostgreSQL, and rejects invalid or
inactive users with 401. Administrator routes check the user's database role
and return 403 for employees; they do not rely solely on a client-supplied
role claim.

## How do you test employee versus administrator access?

Document-management tests use real JWT creation and the application
authentication dependencies. For the live monitoring endpoint, an
administrator request returned 200, an employee request 403, and an
unauthenticated request 401. The new monitoring page still needs a browser
test.

## How do you measure latency and AI cost?

The API uses a monotonic timer for total request latency and records retrieval
duration separately. Provider input/output token counts are stored only when
returned. No authoritative model-price table is configured, so estimated cost
is null. The dashboard reports averages, not p95/p99, and has no budget alert.

## What are the limitations?

The current evaluation is six questions on one sample document and uses
lexical proxy metrics. Injection coverage is one case. PDF extraction is not
OCR. Model availability and behavior are external. There are nine unresolved
Python dependency advisory findings, no full clean Compose runtime validation,
no p95/load evidence, and no reviewer-approved training scores. See
[known limitations](known-limitations.md).
