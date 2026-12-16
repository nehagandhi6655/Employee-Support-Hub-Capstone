# Employee Support Hub
## Functional and Non-Functional Requirements

**Project:** Employee Support Hub  
**Document:** Requirements Specification  
**Version:** 1.0  
**Status:** Draft – Pending Review

---

# 1. Introduction

This document defines the functional and non-functional requirements of Employee Support Hub.

The application combines a full-stack employee support ticketing system with an AI-powered knowledge assistant using Retrieval-Augmented Generation (RAG).

The system will provide secure access to employees and administrators while ensuring reliability, maintainability, security and measurable AI performance.

# 2. Functional Requirements

## FR-01: User Registration

- The system shall allow new employees to register.
- The system shall collect name, email and password.
- The system shall validate user inputs.
- The system shall prevent duplicate email registrations.
- Passwords shall be securely hashed before storage.

## FR-02: User Authentication

- The system shall provide a login interface.
- The backend shall authenticate registered users.
- The system shall generate JWT access tokens.
- Protected endpoints shall require valid authentication.
- Invalid credentials shall return appropriate error messages.

## FR-03: Role-Based Authorization

The system shall support two primary roles:

**Employee**
- Access personal dashboard.
- Create support tickets.
- View personal tickets.
- Ask questions through the AI assistant.

**Administrator**
- Access administrative dashboard.
- View all support tickets.
- Update ticket status.
- Monitor application performance.
- Manage approved knowledge documents.

The system shall prevent employees from accessing administrative operations.

## FR-04: Ticket Creation

- Employees shall be able to create support tickets.
- Each ticket shall have a title and description.
- Tickets shall support categories.
- Tickets shall support priority levels.
- The system shall generate a unique ticket identifier.
- Ticket creation shall be stored in PostgreSQL.

## FR-05: Ticket Management

- Employees shall view their own tickets.
- Administrators shall view all tickets.
- Administrators shall update ticket status.
- Ticket status shall include Open, In Progress, Resolved and Closed.
- The system shall maintain ticket creation and modification timestamps.

## FR-06: Employee Dashboard

The employee dashboard shall display:

- Welcome information.
- Total submitted tickets.
- Open tickets.
- Resolved tickets.
- Recent ticket activity.
- AI knowledge assistant access.

## FR-07: Administrator Dashboard

The administrator dashboard shall display:

- Total tickets.
- Open tickets.
- In-progress tickets.
- Resolved tickets.
- Ticket priority distribution.
- Recent support activity.
- AI performance information.

## FR-08: Knowledge Document Management

- Administrators shall upload approved knowledge documents.
- The system shall support PDF and text documents initially.
- Documents shall be extracted and processed.
- Documents shall be divided into smaller text chunks.
- Document metadata shall be maintained.
- Only approved documents shall be used by the RAG pipeline.

## FR-09: Document Embedding and Storage

- HuggingFace shall generate document embeddings.
- ChromaDB shall store vector representations.
- The system shall associate chunks with document identifiers.
- Document metadata shall support source identification.

## FR-10: AI Knowledge Assistant

- Employees shall submit natural-language questions.
- The system shall retrieve relevant document chunks.
- Gemini shall generate answers using retrieved context.
- Responses shall include supporting citations.
- The assistant shall indicate when sufficient information is unavailable.
- The assistant shall not invent company policies.

## FR-11: Structured AI Responses

The AI response shall follow a predefined structure containing:

- Answer.
- Source references.
- Confidence or retrieval status.
- Response status.
- Error information when applicable.

Pydantic shall validate the response before returning it to the frontend.

## FR-12: AI Error Handling

The system shall handle:

- API connection failures.
- Invalid model responses.
- Retrieval failures.
- Empty user questions.
- Unsupported document formats.
- API rate limits.
- Model timeouts.

Appropriate fallback messages shall be displayed.

## FR-13: RAG Evaluation

The project shall include:

- Retrieval evaluation.
- Answer relevance evaluation.
- Faithfulness evaluation.
- Citation validation.
- A predefined evaluation dataset.
- Measurable evaluation thresholds.

## FR-14: Security Testing

The application shall include tests for:

- Prompt injection.
- Authentication bypass.
- Unauthorized resource access.
- Role-based access violations.
- Input validation failures.
- Sensitive information exposure.

## FR-15: Monitoring and Observability

The system shall capture:

- API request counts.
- AI request counts.
- Response latency.
- Token usage.
- Estimated AI cost.
- Failed requests.
- Application errors.

## FR-16: Automated Testing

The project shall include:

- Backend unit tests.
- API integration tests.
- Frontend tests.
- Playwright end-to-end tests.
- AI evaluation tests.
- Security tests.

## FR-17: CI/CD

GitHub Actions shall:

- Run Python linting.
- Execute automated tests.
- Perform security checks.
- Validate project quality.
- Prevent unsuccessful checks from passing the CI workflow.

## FR-18: Containerization

- The backend shall run inside a Docker container.
- The frontend shall run inside a Docker container.
- PostgreSQL shall run as a separate service.
- Docker Compose shall manage the services.
- Health checks shall be configured.

## FR-19: Documentation

The project shall include:

- README.
- Installation instructions.
- Architecture documentation.
- API documentation.
- Security review.
- Evaluation report.
- Deployment guide.
- Model card.
- Prompt card.
- AI usage log.
- Known limitations.

---

# 3. Non-Functional Requirements

## NFR-01: Security

- Passwords must be securely hashed.
- JWT authentication must be implemented.
- Role-based authorization must be enforced.
- API credentials must not be committed to Git.
- Sensitive information must not appear in application logs.
- The application must validate incoming data.
- Prompt injection risks must be evaluated.

## NFR-02: Performance

Initial pilot targets:

- Normal backend API requests: p95 latency below 1 second under the defined local test load.
- AI responses: p95 latency target below 10 seconds under the defined test conditions.
- Dashboard data should load efficiently.
- Database queries should avoid unnecessary operations.

AI latency targets will be measured separately from normal API latency.

## NFR-03: Reliability

- API failures must return controlled error responses.
- Database connection failures must be handled gracefully.
- AI service failures must not crash the application.
- Docker services shall include health checks.
- Critical application operations shall be logged.

## NFR-04: Scalability

- Backend services shall use a modular architecture.
- Database access shall use SQLAlchemy.
- Document retrieval shall use vector search.
- The system shall support future expansion of document collections and users.

## NFR-05: Maintainability

- Code shall follow consistent naming conventions.
- Python code shall be linted using Ruff.
- Backend components shall be separated into modules.
- Environment-specific settings shall be configurable.
- Git commits shall represent meaningful development milestones.

## NFR-06: Usability

- The interface shall be responsive.
- Navigation shall be consistent.
- Error messages shall be understandable.
- Forms shall provide validation feedback.
- The AI assistant shall clearly display document references.

## NFR-07: Testability

- Application components shall support automated testing.
- Critical APIs shall have test coverage.
- Authentication and authorization shall have negative tests.
- RAG evaluation shall use a repeatable dataset.
- CI shall enforce evaluation thresholds.

## NFR-08: AI Governance

- AI answers must be grounded in retrieved documents.
- Unsupported answers must be handled safely.
- AI-generated content must be validated.
- Prompt injection must be tested.
- Model and prompt versions must be documented.
- Human verification must be maintained for important administrative decisions.

## NFR-09: Deployment

- The application shall support Docker-based deployment.
- Configuration shall be managed through environment variables.
- Secrets shall remain outside container images.
- Database persistence shall be configured.
- Application health shall be monitored.

---

# 4. Technology Constraints

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Authentication | JWT |
| Validation | Pydantic |
| LLM | Gemini API |
| RAG framework | LangChain |
| Embeddings | HuggingFace |
| Vector database | ChromaDB |
| Testing | Pytest |
| E2E testing | Playwright |
| Linting | Ruff |
| Security | Bandit and dependency scanning |
| CI/CD | GitHub Actions |
| Deployment | Docker and Docker Compose |
| Version control | Git |

---

# 5. Acceptance of Requirements

The requirements will be considered implemented when:

1. Each functional requirement has corresponding implementation evidence.
2. Critical features have automated tests.
3. Security requirements have validation evidence.
4. AI evaluation thresholds are enforced.
5. The application can run using Docker Compose.
6. Documentation is complete.
7. The technical reviewer can demonstrate and verify the application.

**Document Status:** Draft – Pending Technical Review.