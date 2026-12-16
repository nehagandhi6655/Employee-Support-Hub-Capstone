# Employee Support Hub
## Database Data Model

**Project:** Employee Support Hub  
**Database:** PostgreSQL  
**ORM:** SQLAlchemy  
**Migration Tool:** Alembic  
**Version:** 1.0  
**Status:** Draft – Pending Technical Review

---

# 1. Introduction

This document defines the database structure for Employee Support Hub.

The application uses PostgreSQL to store structured information related to employees, administrators, support tickets, document metadata and AI request monitoring.

SQLAlchemy will manage database operations, while Alembic will manage database schema migrations.

ChromaDB will separately store vector embeddings used by the RAG pipeline.

# 2. Database Entities

The application will contain five primary relational entities:

1. Users
2. Tickets
3. Ticket History
4. Documents
5. AI Request Logs

# 3. Users Table

**Table Name:** users

Purpose: Store employee and administrator account information.

| Column | Data Type | Constraints |
|---|---|---|
| id | UUID | Primary Key |
| full_name | VARCHAR(100) | NOT NULL |
| email | VARCHAR(255) | UNIQUE, NOT NULL |
| hashed_password | VARCHAR(255) | NOT NULL |
| role | VARCHAR(20) | NOT NULL |
| is_active | BOOLEAN | DEFAULT TRUE |
| created_at | TIMESTAMP | NOT NULL |
| updated_at | TIMESTAMP | NOT NULL |

Supported roles:

- employee
- admin

Security requirements:

- Passwords must be stored as secure hashes.
- Plain-text passwords must never be stored.
- Email addresses must be unique.
- User roles must be validated.

# 4. Tickets Table

**Table Name:** tickets

Purpose: Store employee support requests.

| Column | Data Type | Constraints |
|---|---|---|
| id | UUID | Primary Key |
| ticket_number | VARCHAR(30) | UNIQUE, NOT NULL |
| title | VARCHAR(200) | NOT NULL |
| description | TEXT | NOT NULL |
| category | VARCHAR(50) | NOT NULL |
| priority | VARCHAR(20) | NOT NULL |
| status | VARCHAR(30) | NOT NULL |
| created_by | UUID | Foreign Key: users.id |
| assigned_to | UUID | Foreign Key: users.id, NULL |
| created_at | TIMESTAMP | NOT NULL |
| updated_at | TIMESTAMP | NOT NULL |

Supported priorities:

- Low
- Medium
- High
- Critical

Supported statuses:

- Open
- In Progress
- Resolved
- Closed

Relationships:

- One employee can create multiple tickets.
- One administrator can be assigned multiple tickets.
- Each ticket belongs to one employee.

# 5. Ticket History Table

**Table Name:** ticket_history

Purpose: Maintain a record of important ticket changes.

| Column | Data Type | Constraints |
|---|---|---|
| id | UUID | Primary Key |
| ticket_id | UUID | Foreign Key: tickets.id |
| changed_by | UUID | Foreign Key: users.id |
| old_status | VARCHAR(30) | NULL |
| new_status | VARCHAR(30) | NOT NULL |
| comment | TEXT | NULL |
| created_at | TIMESTAMP | NOT NULL |

Relationships:

- One ticket can have multiple history records.
- Each history record belongs to one ticket.
- Each history record identifies the user who performed the change.

# 6. Documents Table

**Table Name:** documents

Purpose: Maintain metadata about approved company knowledge documents.

| Column | Data Type | Constraints |
|---|---|---|
| id | UUID | Primary Key |
| filename | VARCHAR(255) | NOT NULL |
| file_type | VARCHAR(20) | NOT NULL |
| file_path | TEXT | NOT NULL |
| uploaded_by | UUID | Foreign Key: users.id |
| status | VARCHAR(30) | NOT NULL |
| chunk_count | INTEGER | DEFAULT 0 |
| created_at | TIMESTAMP | NOT NULL |
| updated_at | TIMESTAMP | NOT NULL |

Supported document types:

- PDF
- TXT

Document processing statuses:

- Uploaded
- Processing
- Indexed
- Failed
- Archived

Additional information:

- Actual document content will be processed separately.
- Vector embeddings will be stored in ChromaDB.
- Document identifiers will connect retrieved chunks to their original documents.
- Only authorized administrators can upload documents.

# 7. AI Request Logs Table

**Table Name:** ai_request_logs

Purpose: Track AI request performance, token consumption and estimated costs.

| Column | Data Type | Constraints |
|---|---|---|
| id | UUID | Primary Key |
| user_id | UUID | Foreign Key: users.id, NULL |
| request_id | VARCHAR(100) | UNIQUE, NOT NULL |
| model_name | VARCHAR(100) | NOT NULL |
| input_tokens | INTEGER | DEFAULT 0 |
| output_tokens | INTEGER | DEFAULT 0 |
| latency_ms | INTEGER | NOT NULL |
| estimated_cost | NUMERIC(12,6) | DEFAULT 0 |
| status | VARCHAR(30) | NOT NULL |
| created_at | TIMESTAMP | NOT NULL |

Important considerations:

- Token usage should be recorded where available.
- Estimated costs must use documented model pricing.
- Sensitive prompts and personal information must not be stored unnecessarily.
- Request identifiers should support troubleshooting.

# 8. Entity Relationships

## Users and Tickets

- One user can create many tickets.
- One user can be assigned many tickets.
- Each ticket has one creator.

## Tickets and Ticket History

- One ticket can have multiple history records.
- Each history record belongs to one ticket.

## Users and Documents

- One administrator can upload multiple documents.
- Each document records its uploader.

## Users and AI Request Logs

- One user can generate multiple AI requests.
- Each AI request can optionally be associated with a user.

# 9. Database Relationship Diagram

```text
USERS
  |
  | 1
  |
  | Many
TICKETS
  |
  | 1
  |
  | Many
TICKET_HISTORY


USERS
  |
  | 1
  |
  | Many
DOCUMENTS


USERS
  |
  | 1
  |
  | Many
AI_REQUEST_LOGS
```

# 10. Database Constraints

The database shall enforce:

- Primary key constraints.
- Foreign key constraints.
- Unique email addresses.
- Unique ticket numbers.
- Unique AI request identifiers.
- Non-null constraints for required fields.
- Valid role values.
- Valid ticket priority values.
- Valid ticket status values.
- Valid document processing statuses.

Appropriate indexes will be created for frequently queried columns, including:

- users.email
- tickets.created_by
- tickets.status
- tickets.priority
- tickets.ticket_number
- documents.status
- ai_request_logs.created_at

# 11. Data Integrity and Security

The application shall:

- Use parameterized database operations through SQLAlchemy.
- Hash passwords before storage.
- Enforce foreign key relationships.
- Restrict employee access to their own tickets.
- Restrict administrative operations to administrators.
- Avoid storing sensitive information in AI logs.
- Use environment variables for database credentials.
- Maintain database migration history.

# 12. Vector Database Design

ChromaDB will be maintained separately from PostgreSQL.

Each vector record will contain:

- Chunk identifier.
- Document identifier.
- Text content.
- Embedding vector.
- Source filename.
- Page number where available.
- Chunk metadata.

The document identifier will connect retrieved chunks to the relational documents table.

This enables the AI assistant to display source citations.

# 13. Database Migration Strategy

Alembic will manage database migrations.

Migration activities:

1. Initialize Alembic.
2. Configure SQLAlchemy metadata.
3. Generate initial migration.
4. Review migration scripts.
5. Apply migrations.
6. Verify database tables.
7. Maintain migration history.

# 14. Expected Outcome

This data model provides a structured database foundation for:

- Employee management.
- Administrator management.
- Support ticket management.
- Ticket history tracking.
- Knowledge document management.
- AI request monitoring.
- RAG document citation support.

**Document Status:** Draft – Pending Technical Review.