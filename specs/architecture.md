# Employee Support Hub
## System Architecture Document

**Project:** Employee Support Hub  
**Version:** 1.0  
**Architecture Style:** Modular Full-Stack Architecture with RAG Integration  
**Status:** Draft – Pending Technical Review

---

# 1. Introduction

This document describes the technical architecture of Employee Support Hub.

The application combines a full-stack employee support management system with an AI-powered Retrieval-Augmented Generation (RAG) assistant.

The architecture separates frontend presentation, backend business logic, persistent storage, AI processing and deployment infrastructure.

# 2. Architecture Overview

The application consists of the following major layers:

1. Presentation Layer.
2. Application and API Layer.
3. Data Persistence Layer.
4. AI and Retrieval Layer.
5. Monitoring and Observability Layer.
6. Deployment and Infrastructure Layer.

## 2.1 Presentation Layer

**Technology:** React, TypeScript and Tailwind CSS.

Responsibilities:

- Display employee dashboard.
- Display administrator dashboard.
- Provide registration and login interfaces.
- Provide support ticket management interfaces.
- Provide AI knowledge assistant interface.
- Display AI answers and citations.
- Display application notifications and errors.
- Communicate with backend REST APIs.

## 2.2 Application and API Layer

**Technology:** Python and FastAPI.

Responsibilities:

- Handle HTTP requests.
- Authenticate users.
- Enforce role-based authorization.
- Manage employee information.
- Manage support tickets.
- Process document uploads.
- Coordinate RAG operations.
- Validate structured AI responses.
- Handle application errors.
- Expose monitoring information.

## 2.3 Data Persistence Layer

**Technology:** PostgreSQL and SQLAlchemy.

Responsibilities:

- Store employee information.
- Store hashed passwords.
- Store user roles.
- Store support tickets.
- Store ticket status and priority.
- Store document metadata.
- Store relevant application records.
- Maintain relational data integrity.

Alembic will manage database schema migrations.

## 2.4 AI and Retrieval Layer

**Technologies:**

- Gemini API.
- LangChain.
- HuggingFace Embeddings.
- ChromaDB.

Responsibilities:

- Load approved knowledge documents.
- Extract document content.
- Divide documents into chunks.
- Generate vector embeddings.
- Store embeddings in ChromaDB.
- Retrieve relevant document chunks.
- Construct context-aware prompts.
- Generate AI responses.
- Validate structured outputs.
- Return supporting citations.

## 2.5 Monitoring Layer

Responsibilities:

- Record application logs.
- Track API latency.
- Track AI response latency.
- Track token consumption.
- Estimate AI usage costs.
- Record request failures.
- Provide monitoring dashboards.

# 3. High-Level System Architecture

```text
                    EMPLOYEE / ADMIN
                           |
                           v
                 REACT + TYPESCRIPT
                    FRONTEND
                           |
                    HTTPS / REST
                           |
                           v
                  FASTAPI BACKEND
                           |
          +----------------+----------------+
          |                |                |
          v                v                v
     AUTH MODULE      TICKET MODULE      AI MODULE
          |                |                |
          |                v                v
          |            POSTGRESQL       LANGCHAIN
          |                |                |
          |                |          +-----+------+
          |                |          |            |
          |                |          v            v
          |                |     CHROMADB     GEMINI API
          |                |          |
          |                |          v
          |                |     RETRIEVED
          |                |     DOCUMENTS
          |                |
          +----------------+----------------+
                           |
                           v
                  LOGGING & MONITORING
```

# 4. Frontend Architecture

The React frontend will use a modular component structure.

Planned components:

- LoginPage
- RegisterPage
- EmployeeDashboard
- AdminDashboard
- TicketList
- TicketCard
- CreateTicketForm
- AIChatInterface
- CitationViewer
- MonitoringDashboard
- NavigationBar

Frontend responsibilities:

- Manage user interactions.
- Validate form inputs.
- Communicate with backend APIs.
- Display application data.
- Handle loading states.
- Handle API errors.
- Display authentication status.

Protected pages will require appropriate authentication and authorization.

# 5. Backend Architecture

The FastAPI backend will follow a modular architecture.

Planned modules:

### Authentication Module

- User registration.
- Login.
- Password hashing.
- JWT generation.
- Authentication dependencies.
- Role-based authorization.

### Ticket Module

- Create tickets.
- Retrieve tickets.
- Update ticket status.
- Validate ticket ownership.
- Administrative ticket operations.

### Document Module

- Upload documents.
- Validate file formats.
- Extract text.
- Generate chunks.
- Create embeddings.
- Store document metadata.

### RAG Module

- Process employee questions.
- Generate query embeddings.
- Retrieve relevant chunks.
- Construct prompts.
- Call Gemini.
- Validate AI responses.
- Generate citations.

### Evaluation Module

- Retrieval evaluation.
- Answer evaluation.
- Faithfulness evaluation.
- Citation validation.
- Evaluation reporting.

### Monitoring Module

- Request logging.
- AI latency tracking.
- Token tracking.
- Cost estimation.
- Error monitoring.

# 6. RAG Architecture

The RAG pipeline contains two major workflows.

## 6.1 Document Ingestion Workflow

1. Administrator uploads an approved document.
2. Backend validates the file.
3. Document content is extracted.
4. Extracted content is divided into chunks.
5. HuggingFace generates embeddings.
6. ChromaDB stores embeddings.
7. Metadata is associated with each chunk.
8. Document processing status is recorded.

## 6.2 Question Answering Workflow

1. Employee submits a question.
2. Backend validates the request.
3. Query embedding is generated.
4. ChromaDB retrieves relevant document chunks.
5. Retrieved content is checked for relevance.
6. A controlled prompt is constructed.
7. Gemini generates an answer.
8. Pydantic validates the response.
9. Citation information is attached.
10. Backend returns the structured response.
11. Frontend displays the answer and sources.

If sufficient supporting information is unavailable, the assistant must return an appropriate fallback response.

# 7. Database Architecture

PostgreSQL will maintain structured application data.

Planned entities:

- Users
- Tickets
- Documents
- Ticket History
- AI Request Logs

SQLAlchemy will manage database interactions.

Alembic will manage database migrations.

ChromaDB will maintain vector embeddings separately from the relational database.

# 8. API Communication

The frontend will communicate with FastAPI through REST endpoints.

Planned API groups:

| API Group | Responsibility |
|---|---|
| /api/auth | Registration and login |
| /api/users | User information |
| /api/tickets | Ticket management |
| /api/admin | Administrative operations |
| /api/documents | Knowledge document management |
| /api/ai | AI question answering |
| /api/monitoring | Application metrics |
| /health | Application health |

FastAPI will provide interactive API documentation.

# 9. Security Architecture

Security controls include:

- JWT authentication.
- Password hashing.
- Role-based authorization.
- Resource ownership validation.
- Input validation.
- Secure environment configuration.
- Restricted document access.
- Prompt injection testing.
- Sensitive information redaction.
- Dependency vulnerability scanning.
- Controlled AI output validation.

Retrieved document content and user questions will be treated as untrusted input.

# 10. Monitoring and Observability Architecture

The monitoring system will collect:

- API request counts.
- API response times.
- AI response latency.
- Input and output token usage.
- Estimated AI costs.
- Retrieval performance.
- Failed requests.
- Application errors.

Structured logs and request identifiers will support troubleshooting.

# 11. Deployment Architecture

The application will use Docker Compose.

Planned services:

1. Frontend container.
2. Backend container.
3. PostgreSQL container.

ChromaDB will initially use persistent application storage and will be configured as a separately managed service if required by the final deployment design.

Deployment requirements:

- Multi-stage Dockerfiles.
- Environment variable configuration.
- Persistent database volumes.
- Health checks.
- Service dependencies.
- Container restart policies.
- Secret management.

GitHub Actions will automate testing and quality checks.

# 12. Development and Testing Architecture

The project will use:

- Git for version control.
- Pytest for backend testing.
- Playwright for frontend end-to-end testing.
- Ruff for Python linting.
- Bandit for Python security analysis.
- Dependency scanning for vulnerable packages.
- RAG evaluation tests for AI quality.
- GitHub Actions for CI automation.

# 13. Architecture Decisions

| Decision | Technology | Reason |
|---|---|---|
| Frontend | React | Component-based interface |
| Programming language | Python | AI and backend integration |
| API framework | FastAPI | Typed and asynchronous API support |
| Database | PostgreSQL | Relational data management |
| ORM | SQLAlchemy | Database abstraction |
| Authentication | JWT | Stateless API authentication |
| AI model | Gemini | Language generation |
| Embeddings | HuggingFace | Document vectorization |
| Vector storage | ChromaDB | Semantic retrieval |
| RAG framework | LangChain | Retrieval orchestration |
| Containerization | Docker | Consistent deployment |
| CI/CD | GitHub Actions | Automated validation |

# 14. Architecture Limitations

- AI quality depends on document quality.
- External model availability is not guaranteed.
- Retrieval performance depends on chunking and embedding quality.
- AI cost depends on model usage.
- The initial version targets a controlled pilot environment.
- Additional scaling and enterprise integrations may be required for production.

# 15. Expected Outcome

The architecture provides a modular foundation for developing, evaluating, testing and deploying Employee Support Hub.

It ensures that the full-stack application and AI assistant operate together while maintaining clear separation of responsibilities.

**Document Status:** Draft – Pending Technical Review.