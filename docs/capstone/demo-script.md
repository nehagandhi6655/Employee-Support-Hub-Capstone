# Ten-minute final capstone demonstration

**Audience:** Technical reviewer / manager  
**Preparation:** Use only sample policy data and test accounts. Do not show
`.env`, passwords, JWTs, API keys, personal employee information, or raw
provider logs. Rehearse the explanations independently; do not read AI-written
descriptions as a substitute for understanding.

| Time | Demonstration |
|---|---|
| 0:00–1:00 | State the problem: policy answers are scattered, support requests are hard to track, and repeated questions burden support teams. Describe the goal: authenticated ticketing plus a cited, evidence-grounded policy assistant. |
| 1:00–2:00 | Show the architecture diagram. Explain FastAPI, PostgreSQL, React, local ChromaDB, embeddings, and the external Gemini boundary. Note which parts are verified and which deployment checks remain open. |
| 2:00–3:00 | In an employee session, log in with the pre-provisioned test account. Show the employee dashboard and explain that API access is protected by a bearer JWT and database-resolved active user. |
| 3:00–4:00 | Create a sample support ticket, show it in the employee ticket list, and explain status tracking. Do not use a real employee issue. |
| 4:00–5:00 | Switch to the administrator test session. Show administrator ticket management and a status update; switch back only if time permits to show the employee-visible status. |
| 5:00–6:00 | Open Document Management. Select the sample leave-policy PDF, provide a title, upload, and show processed status, filename, size, and date. Explain PDF validation, section chunking, and metadata storage. |
| 6:00–7:00 | Ask a supported leave-policy question. Show the answer and source/section/page citation. Explain that cosine retrieval precedes generation and that citations derive from retrieved metadata. |
| 7:00–8:00 | Ask an unsupported question (for example, international travel reimbursement). Show the safe fallback and no citation. Briefly explain the similarity threshold and that it cannot eliminate all hallucinations. |
| 8:00–9:00 | Show evaluation/test evidence: 25 backend tests, build/lint/compile results, and the six-case RAG score table. Explain the small lexical test set and open Python dependency findings rather than overstating the 1.00 scores. |
| 9:00–10:00 | Show AI monitoring for request counts, outcome, average latency, retrieval duration, and available tokens. Demonstrate employee 403 and anonymous 401 only if prepared. Close with the Docker API-image failure, open dependency audit, known limitations, and next actions. |

## Technical facts to be ready to explain

- Chunking: PDF pages; numbered sections; 120-word chunks; 25-word overlap.
- Embeddings: normalized `all-MiniLM-L6-v2` vectors for text and queries.
- Retrieval: ChromaDB `PersistentClient`, cosine distance, top five, threshold
  0.40, near-best margin 0.02.
- Authorization: bearer JWT signature, active-user lookup, database role check.
- Monitoring: latency/outcome, optional provider usage counts; cost not
  calculated.
- Security status: nine Python advisory findings remain unresolved.

See [technical Q&A](technical-qa.md) for prepared answers.

## Screenshot checklist

1. Employee ticket list with sample/non-personal data.
2. Administrator Document Management list showing `processed`.
3. Supported answer with citation.
4. Unsupported fallback.
5. Evaluation result summary.
6. Admin monitoring dashboard.
7. Test/build/scan terminal summaries with all credentials and personal data
   excluded.

The script is prepared, but a live presentation and screenshots have not been
recorded as evidence.
