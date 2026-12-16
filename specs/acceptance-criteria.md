# Employee Support Hub
## Acceptance Criteria

**Project:** Employee Support Hub  
**Version:** 1.0  
**Status:** Draft – Pending Review

---

# 1. Introduction

This document defines the acceptance criteria for the Employee Support Hub application.

Each feature must satisfy its specified conditions before it can be considered complete.

The criteria will be used during development, testing, quality assurance and final capstone evaluation.

# 2. Authentication and Authorization

## AC-01: Employee Registration

**Related Story:** US-01

Acceptance criteria:

- A new employee must be able to register.
- Name, email and password fields must be validated.
- Invalid email formats must be rejected.
- Duplicate email registration must be prevented.
- Passwords must be stored as secure hashes.
- Successful registration must return an appropriate response.

**Verification:** Registration API tests.

## AC-02: User Login

**Related Story:** US-02

Acceptance criteria:

- Registered users must be able to log in.
- Valid credentials must generate a JWT access token.
- Invalid credentials must return an authentication error.
- Expired or invalid tokens must be rejected.
- Protected endpoints must require authentication.

**Verification:** Authentication and negative authorization tests.

## AC-03: Role-Based Authorization

**Related Stories:** US-10, US-16

Acceptance criteria:

- Employee accounts must have employee permissions.
- Administrator accounts must have administrator permissions.
- Employees must not access administrative endpoints.
- Unauthorized operations must return HTTP 403.
- Unauthenticated requests must return HTTP 401.
- Users must not be able to modify their own role through ordinary profile updates.

**Verification:** Role-based access control tests.

# 3. Employee Dashboard

## AC-04: Dashboard Display

**Related Story:** US-03

Acceptance criteria:

- Authenticated employees must access their dashboard.
- The dashboard must display employee information.
- Ticket statistics must be displayed.
- Recent ticket activity must be visible.
- Dashboard information must belong to the authenticated employee.

**Verification:** Frontend and API integration tests.

# 4. Support Ticket Management

## AC-05: Ticket Creation

**Related Story:** US-04

Acceptance criteria:

- Authenticated employees must be able to create tickets.
- Ticket title must not be empty.
- Ticket description must be validated.
- Priority must be selected from supported values.
- Category must be selected from supported values.
- Each ticket must receive a unique identifier.
- The ticket must be stored in PostgreSQL.
- Newly created tickets must initially have Open status.

**