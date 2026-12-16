# Employee Support Hub
## User Stories and Priorities

**Project:** Employee Support Hub  
**Version:** 1.0  
**Status:** Draft – Pending Review

---

# 1. Introduction

This document describes the user stories for Employee Support Hub.

User stories represent the functional expectations of employees and administrators.

The stories will guide frontend development, backend API implementation, testing and final capstone evaluation.

# 2. User Roles

The application supports two primary user roles.

### 2.1 Employee

An employee uses the application to:
- Access the support platform.
- Create support tickets.
- Track ticket progress.
- Ask questions using the AI knowledge assistant.
- View answers supported by company documents.

### 2.2 Administrator

An administrator uses the application to:
- Manage employee support tickets.
- Update ticket statuses.
- Upload knowledge documents.
- Monitor application activity.
- Review AI performance metrics.

# 3. Employee User Stories

### US-01: Employee Registration

**Priority:** High

As an employee, I want to create an account so that I can access the support platform.

**Expected Outcome:**
- Registration form is available.
- User information is validated.
- Duplicate email registration is prevented.
- Passwords are securely stored.

### US-02: Employee Login

**Priority:** High

As an employee, I want to log in securely so that I can access my personal dashboard.

**Expected Outcome:**
- Valid credentials allow login.
- Invalid credentials are rejected.
- JWT authentication is implemented.
- Protected resources require authentication.

### US-03: View Employee Dashboard

**Priority:** High

As an employee, I want to view my dashboard so that I can understand my support activity.

**Expected Outcome:**
- Display employee information.
- Display total tickets.
- Display open tickets.
- Display resolved tickets.
- Display recent activity.

### US-04: Create Support Ticket

**Priority:** High

As an employee, I want to create a support ticket so that I can request assistance.

**Expected Outcome:**
- Employee can enter a ticket title.
- Employee can describe the issue.
- Employee can select a category.
- Employee can select priority.
- System generates a ticket identifier.

### US-05: View My Tickets

**Priority:** High

As an employee, I want to view my submitted tickets so that I can track their progress.

**Expected Outcome:**
- Display tickets belonging to the logged-in employee.
- Display ticket status.
- Display ticket priority.
- Display ticket creation date.

### US-06: Track Ticket Status

**Priority:** High

As an employee, I want to track the status of my ticket so that I know whether my issue is being handled.

**Expected Outcome:**
- Display Open status.
- Display In Progress status.
- Display Resolved status.
- Display Closed status.

### US-07: Ask AI Knowledge Questions

**Priority:** High

As an employee, I want to ask questions about company policies so that I can obtain information quickly.

**Expected Outcome:**
- Provide a question input field.
- Submit natural-language questions.
- Retrieve relevant policy documents.
- Generate an AI response.
- Display the answer.

### US-08: View AI Citations

**Priority:** High

As an employee, I want to view the sources supporting an AI answer so that I can verify the information.

**Expected Outcome:**
- Display document names.
- Display relevant source references.
- Display citations associated with the answer.
- Avoid unsupported answers.

### US-09: Handle Unavailable Information

**Priority:** High

As an employee, I want the AI assistant to inform me when information is unavailable so that I do not receive misleading answers.

**Expected Outcome:**
- Detect insufficient retrieved information.
- Display an appropriate fallback message.
- Avoid generating unsupported company policies.

# 4. Administrator User Stories

### US-10: Administrator Login

**Priority:** High

As an administrator, I want to log in securely so that I can access administrative functions.

**Expected Outcome:**
- Administrator authentication.
- Role verification.
- Restricted administrative access.

### US-11: View All Support Tickets

**Priority:** High

As an administrator, I want to view all employee support tickets so that I can manage support requests.

**Expected Outcome:**
- Display all tickets.
- Display employee information where authorized.
- Display ticket status and priority.
- Support filtering and searching.

### US-12: Update Ticket Status

**Priority:** High

As an administrator, I want to update ticket status so that employees can track support