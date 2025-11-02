# Software Requirements Specification (SRS)

## Accounting Module — Hotchpotch Digital Accounting System

Version: 1.0
Date: 2025-10-25
Owner: Hotchpotch Digital

## Revision History


| Version | Date | Author | Description |
| --- | --- | --- | --- |
| 1.0 | 2025-10-25 | Team | Accounting SRS |

## Table of Contents

Introduction

1.1 Purpose

1.2 Scope

1.3 Definitions, Acronyms, Abbreviations

1.4 References

1.5 Overview

Overall Description

2.1 Product Perspective

2.2 Product Functions

2.3 User Classes and Characteristics

2.4 Operating Environment

2.5 Design and Implementation Constraints

2.6 Assumptions and Dependencies

System Features and Functional Requirements

3.1 Role-Based Access Control (RBAC)

3.2 Chart of Accounts

3.3 Journal Entries and Posting Workflow

3.4 General Ledger

3.5 Trial Balance

3.6 Financial Reports (P&L, Balance Sheet; Cash Flow—Future)

3.7 Data Export (CSV)

3.8 Audit Trail (immutable)

External Interface Requirements

4.1 User Interface (React)

4.2 REST API (NestJS)

4.3 Authentication and Authorization

4.4 Error Handling, Pagination, Sorting, Filtering

Data Requirements

5.1 Data Model and Entities

5.2 Field-Level Constraints and Validation

5.3 Derived Data and Calculations

5.4 Indexing and Performance Considerations

Non-Functional Requirements

6.1 Performance

6.2 Security

6.3 Reliability and Availability

6.4 Maintainability and Supportability

6.5 Usability and Accessibility

6.6 Localization and Timezones

6.7 Compliance and Auditability

Reporting Specifications

Initialization and Migration

Acceptance Criteria and Test Scenarios

Out of Scope (Initial Release)

Glossary

Diagrams (Architecture, ER, Sequence, State, RBAC Matrix)

## 1. Introduction

### 1.1 Purpose

This SRS defines the Accounting Module requirements for Hotchpotch Digital Ltd’s CRM & Accounting System. It will guide backend (NestJS + Prisma), frontend (React), QA, and stakeholders to deliver a robust double-entry accounting subsystem tailored for software firms.

### 1.2 Scope

The Accounting Module includes:

- Chart of Accounts (CoA) management

- Journal Entries (JEs) with double-entry validation and posting workflow

- General Ledger (GL)

- Trial Balance (TB)

- Financial Reports: Profit & Loss (P&L), Balance Sheet (BS) -

Role-based access and immutable audit trail

- CSV exports

Excludes: AR/AP subledgers, cash flow statement (initially), budgeting, multi-currency.

### 1.3 Definitions, Acronyms, Abbreviations

CoA: Chart of Accounts

GL: General Ledger

JE: Journal Entry

TB: Trial Balance

P&L: Profit and Loss

BS: Balance Sheet

RBAC: Role-Based Access Control

CRUD: Create, Read, Update, Delete

### 1.4 References

Accounting Module Documentation (Jan 2024) provided by Hotchpotch Digital Ltd

GAAP/IFRS principles for double-entry bookkeeping (general guidance)

### 1.5 Overview

This document details the functional and non-functional requirements, data model, API, validations, and diagrams necessary to implement the Accounting Module.

## 2. Overall Description

### 2.1 Product Perspective

The Accounting Module is a core subsystem of the Hotchpotch CRM & Accounting platform. It interacts with: - Authentication/Identity - Database (PostgreSQL via Prisma) - UI (React)

### 2.2 Product Functions

Manage hierarchical CoA with account codes and types

Create/edit/delete draft JEs; post with double-entry enforcement

Maintain GL with running balances

Produce TB, P&L, BS in real time

Enforce RBAC; record audit trail

Export reports and ledgers to CSV

### 2.3 User Classes and Characteristics

Admin: Full access, configuration, user/role management

Accountant: Full accounting operations, postings, reports, CoA management

Manager: Read-only financial reports and analytics

Auditor: Read-only to all accounting data; export capability

Sales: Limited access to revenue-related views (read-only)

### 2.4 Operating Environment

Backend: NestJS (Node.js LTS), Prisma ORM, PostgreSQL

Frontend: React (latest stable), modern browsers (Chrome, Firefox, Safari, Edge)

All services over HTTPS/TLS

### 2.5 Design and Implementation Constraints

Double-entry invariants enforced on posting

Posted JEs are immutable; corrections via reversal entries

UTC storage for all timestamps

ACID-compliant database transactions

### 2.6 Assumptions and Dependencies

Single legal entity and single currency

Authentication provider supplies authenticated user identity (Bearer tokens)

Accurate server time (NTP); all dates/times in UTC

## 3. System Features and Functional Requirements

### 3.1 Role-Based Access Control (RBAC)

RBAC-001: Roles: Admin, Accountant, Manager, Auditor, Sales.

RBAC-002: Only Admin manages users/roles/system settings.

RBAC-003: Accountant can create/edit/delete draft JEs; post JEs; manage CoA; view all reports.

RBAC-004: Manager can view financial reports and dashboards; cannot post or modify CoA.

RBAC-005: Auditor can read all accounting data (CoA, JE, GL, TB, reports) and export; no writes.

RBAC-006: Sales can view revenue-related summaries; no writes to accounting data.

RBAC-007: Backend authorization enforced per endpoint and action; unauthorized -> 403.

Acceptance: Attempting disallowed actions yields 403 Forbidden.

### 3.2 Chart of Accounts

COA-001: Account types: Asset (1000–1999), Liability (2000–2999), Equity (3000–3999), Revenue (4000–4999), Expense (5000–5999).

COA-002: 4-digit unique account codes; hierarchical parent-child structure.

COA-003: Create, read, update, archive accounts. Archive prevents future postings.

COA-004: Account type cannot be changed after ledger activity exists.

COA-005: Accounts with activity cannot be deleted; only archived.

COA-006: Search, sort, filter (by type), pagination provided.

COA-007: Contra-accounts (e.g., 1130 Accumulated Depreciation) reduce related categories in reporting.

COA-008: Track metadata: code, name, type, parentId, archived, createdAt, updatedAt.

Acceptance: - Duplicate code returns 409 Conflict. - Changing type after activity returns 422 Unprocessable Entity.

### 3.3 Journal Entries and Posting Workflow

JE-001: JE header: id, date (accounting date), description, reference (optional, unique if provided), status ∈ {draft, posted}.

JE-002: JE lines: accountId, debit (>= 0), credit (>= 0); exactly one side > 0 per line; lineNumber.

JE-003: Posting validation: sum(debit) == sum(credit); no line references archived accounts; date valid.

JE-004: Posted JEs are immutable; edits are forbidden.

JE-005: Draft JEs are editable and deletable.

JE-006: Posting creates ledger entries atomically and sets JE status=posted, postedAt, postedBy.

JE-007: Reversal: system supports creating an automatic reversing JE that negates all lines with a specified reversal date; original remains unchanged; both posted.

JE-008: Reference numbering tracked; uniqueness enforced if provided.

JE-009: Attachments metadata allowed (optional future storage).

JE-010: Period lock (if implemented later) prevents posting into locked periods.

Acceptance: - Unbalanced JE on post -> 422 with details. - Attempt to edit posted JE -> 409 Conflict with guidance to reverse.

### 3.4 General Ledger

GL-001: Query by accountId with dateFrom/dateTo filters.

GL-002: Provide opening balance as of dateFrom.

GL-003: Return transactions in chronological order with running balance per row.

GL-004: Natural balance rules:

Assets/Expenses: debit increases, credit decreases

Liabilities/Equity/Revenue: credit increases, debit decreases

GL-005: Text search by description/reference.

GL-006: Export to CSV.

Acceptance: - Running balances match expected accumulation from posted JEs.

### 3.5 Trial Balance

TB-001: As-of date report across accounts.

TB-002: Totals of debits and credits must be equal.

TB-003: Optional filters: accountType; includeZero (include zero-balance accounts).

TB-004: Professional formatting and validation indicators.

Acceptance: - For consistent data, total debits == total credits; otherwise system flags inconsistency (should not occur if posting rules enforced).

### 3.6 Financial Reports

Profit & Loss (P&L): - PL-001: Inputs dateFrom/dateTo; aggregates Revenue (4xxx) and Expenses (5xxx). - PL-002: Group by account hierarchy; show subtotals and Net Income (Revenue - Expenses). - PL-003: Export to CSV.

Balance Sheet (BS): - BS-001: As-of date; sections: Assets (current/fixed), Liabilities (current/long-term), Equity. - BS-002: Total Assets == Total Liabilities + Equity. - BS-003: Contra-assets (e.g., Accumulated Depreciation 1130) reduce assets. - BS-004: Retained Earnings equals cumulative net income up to as-of date or sourced from a retained earnings account updated via closing entries.

Cash Flow Statement: - CF-001: Coming soon (outside initial scope).

Acceptance: - P&L and BS reconcile to Trial Balance and GL.

### 3.7 Data Export (CSV)

EXP-001: Export GL, TB, P&L, BS to CSV reflecting current filters/ranges.

EXP-002: Large exports use pagination/streaming to avoid timeouts.

EXP-003: Exports include code, account name, dates, references, debits, credits, balances.

Acceptance: - CSV opens in common spreadsheet tools and matches UI totals.

### 3.8 Audit Trail (immutable)

AUD-001: Record actions on CoA (create/update/archive), JEs (create/update/delete draft, post, reverse).

AUD-002: Capture actor (userId), timestamp (UTC), action, entity, entityId, before/after snapshots where applicable.

AUD-003: Audit logs are append-only; viewable by Admin/Auditor.

Acceptance: - Posting a JE writes an audit entry including JE id and status change.

## 4. External Interface Requirements

### 4.1 User Interface (React)

UI-001: Responsive, desktop-first; functional down to 1024px width.

UI-002: Screens:

CoA list/create/edit/archive with filters and hierarchy view

JE editor (draft), JE viewer (posted), posting dialog with validation results

GL viewer with account selector, date filters, running balance

TB as-of report

P&L and BS report pages with date pickers

Audit log viewer (filters by entity/action/user/date)

UI-003: Data grids: sorting, filtering, pagination, quick search.

UI-004: Inline validation; disabled actions when invalid.

UI-005: Export buttons with role checks.

### 4.2 REST API (NestJS)

Base Path: /api/accounting

Chart of Accounts

GET /chart-of-accounts

POST /chart-of-accounts

GET /chart-of-accounts/:id

PUT /chart-of-accounts/:id

DELETE /chart-of-accounts/:id (archive/soft-delete)

Journal Entries

GET /journal-entries

POST /journal-entries

GET /journal-entries/:id

PUT /journal-entries/:id (draft only)

DELETE /journal-entries/:id (draft only)

POST /journal-entries/:id/post

POST /journal-entries/:id/reverse (creates a new reversing JE)

General Ledger

GET /ledger?accountId={id}&dateFrom={date}&dateTo={date}&q={text}&page={n}&pageSize={n}

Trial Balance

GET /trial-balance?asOfDate={date}&accountType={type}&includeZero={bool}

Financial Reports

GET /financial-reports?reportType={profit-loss|balance-sheet}&dateFrom={date}&dateTo={date}&asOfDate={date}

Common: - JSON bodies and responses; ISO 8601 (UTC) timestamps - Lists return { data, meta { page, pageSize, total } } - Errors: { error: { code, message, details? } }

Example: POST /journal-entries Request

{
  "date": "2024-01-15",
  "description": "Monthly Office Rent",
  "reference": "RENT-JAN-2024",
  "lines": [
    { "accountId": "uuid-5120", "debit": 2500, "credit": 0 },
    { "accountId": "uuid-1001", "debit": 0, "credit": 2500 }
  ]
}

Response 201

{ "data": { "id": "je-uuid", "status": "draft" } }

Errors - 400 Bad Request (schema invalid) - 401 Unauthorized - 403 Forbidden (RBAC) - 409 Conflict (duplicate reference; business rule conflicts) - 422 Unprocessable Entity (double-entry fail; archived account; invalid period)

### 4.3 Authentication and Authorization

Auth-001: All endpoints require authentication via Bearer tokens (JWT or compatible provider) attached to Authorization header.

Auth-002: NestJS guards enforce authentication and role-based authorization.

Auth-003: Tokens must be signed and verifiable server-side.

### 4.4 Error Handling, Pagination, Sorting, Filtering

ERR-001: Error codes are machine-readable (e.g., JE_UNBALANCED, ACCOUNT_ARCHIVED, DUPLICATE_REFERENCE).

PAG-001: page (>=1), pageSize (default 25, max 200).

SORT-001: sort=field:asc|desc on whitelisted fields.

FILTER-001: Query parameters for status, types, dates, and text search across supported endpoints.

## 5. Data Requirements

### 5.1 Data Model and Entities

Core Entities

Account

id (uuid), code (string[4], unique), name (string), type (enum: ASSET, LIABILITY, EQUITY, REVENUE, EXPENSE), parentId (uuid, nullable), archived (bool), createdAt, updatedAt

JournalEntry

id (uuid), date (date), description (string), reference (string nullable, unique if not null), status (enum: DRAFT, POSTED), postedAt (timestamp nullable), postedBy (userId nullable), createdAt, updatedAt

JournalLine

id (uuid), journalEntryId (fk), accountId (fk), debit (decimal(18,2) >=0), credit (decimal(18,2) >=0), description (nullable), lineNumber (int)

LedgerEntry

id (uuid), accountId (fk), journalEntryId (fk), date (date), debit (decimal(18,2)), credit (decimal(18,2)), createdAt

AuditLog

id (uuid), entity (string), entityId (string), action (string), actorId (userId), timestamp (UTC), before (json nullable), after (json nullable)

Conceptual ER Diagram


[Image omitted: image was present in original document]

erDiagram
  Account ||--o{ JournalLine : uses
  JournalEntry ||--|{ JournalLine : has
  JournalEntry ||--o{ LedgerEntry : posts_to
  Account ||--o{ LedgerEntry : aggregates
  AuditLog {
    uuid id
    string entity
    string entityId
    string action
    string actorId
    json before
    json after
    datetime timestamp
  }

### 5.2 Field-Level Constraints and Validation

Account.code: regex {4}$, unique.

Account.type: immutable after first ledger activity.

Account.archived: cannot be posted to when true.

JournalLine: exactly one of debit or credit must be > 0; not both; not both zero.

JE.post: sum(debits) == sum(credits); date provided; accounts exist and not archived.

Decimal precision: monetary fields use decimal(18,2).

### 5.3 Derived Data and Calculations

GL running balance computed by accumulating debits/credits according to natural balance by type.

TB totals compute per account as debit/credit columns such that global totals must match.

P&L: Revenue and Expense totals; net income = revenue - expenses.

BS: Assets = Liabilities + Equity; contra-asset balances reduce assets.

Retained Earnings: cumulative P&L up to as-of date or a dedicated account updated via closing entries.

### 5.4 Indexing and Performance Considerations

Indexes:

Account: (code), (type)

JournalEntry: (date, status)

JournalLine: (journalEntryId), (accountId)

LedgerEntry: (accountId, date)

AuditLog: (entity, entityId, timestamp)

Use database transactions for posting to ensure atomicity.

## 6. Non-Functional Requirements

### 6.1 Performance

GL for one account over a year with up to 100k lines returns < 2s p95.

Posting a JE with up to 200 lines completes < 1s p95.

### 6.2 Security

All traffic over HTTPS/TLS.

Parameterized queries via Prisma.

Least-privilege RBAC on all endpoints.

Secure token storage on client; short-lived access tokens recommended.

### 6.3 Reliability and Availability

Target API availability: 99.9%.

Daily automated backups; recovery tested quarterly.

### 6.4 Maintainability and Supportability

NestJS modular architecture (accounts, journal, ledger, reports, audit).

Prisma schema under version control; migrations automated.

### 6.5 Usability and Accessibility

Consistent forms/tables; inline validation messages.

Keyboard navigation; basic ARIA roles on data grids and forms.

### 6.6 Localization and Timezones

Store all timestamps in UTC; display according to user locale (future enhancement).

Single currency for initial scope.

### 6.7 Compliance and Auditability

Immutable audit trail for critical actions.

Posted JEs immutable; corrections via reversal entries.

## 7. Reporting Specifications

Profit & Loss:

Inputs: dateFrom, dateTo.

Group by account hierarchy.

Outputs: revenue subtotal, expense subtotal, net income; with account-level and parent-level groupings.

Balance Sheet:

Inputs: asOfDate.

Outputs: Assets (current/fixed with contra-asset deductions), Liabilities (current/long-term), Equity (Owner’s Equity, Retained Earnings).

Validation: Assets = Liabilities + Equity.

Trial Balance:

Inputs: asOfDate, optional accountType, includeZero.

Outputs: account code, name, debit, credit, totals.

General Ledger:

Inputs: accountId, dateFrom, dateTo, q (search), pagination.

Outputs: opening balance, list of transactions, running balance per row.

CSV Export: - Include column headers, data types preserved, amounts with 2 decimals.

## 8. Initialization and Migration

Use provided software-firm CoA template (1000–5999) as baseline; allow customization.

Opening balances: a special JE dated on the fiscal year start; then post.

Import tools (optional future) for migrating historical balances.

## 9. Acceptance Criteria and Test Scenarios

Functional

T-COA-001: Create account 5100 Salaries & Wages → 201 Created; retrievable; appears in Expense list.

T-COA-002: Create duplicate code 5100 → 409 Conflict.

T-JE-001: Create draft JE with unbalanced lines; attempt post → 422 with error summary. T-JE-002: Post balanced JE → status=posted; GL entries created; audit recorded.

T-JE-003: Edit posted JE → 409 Conflict; reversal endpoint available.

T-GL-001: GL for 1001 Cash within Jan 2024 → running balance matches expected sample. T-TB-001: TB as of 2024-01-31 → total debits equal total credits.

T-PL-001: P&L for Jan 2024 → totals match aggregated GL.

T-BS-001: BS as of 2024-01-31 → Assets = Liabilities + Equity.

Security

T-AUTH-001: Missing token → 401 Unauthorized.

T-RBAC-001: Manager posts JE → 403 Forbidden.

T-RBAC-002: Auditor exports P&L → 200 OK; file downloads.

Performance

T-PERF-POST-001: Post JE with 200 lines → < 1s p95.

T-PERF-GL-001: GL query with 100k lines/year → < 2s p95.

## 10. Out of Scope (Initial Release)

Multi-currency

AR/AP subledgers, invoicing, and payments

Cash Flow Statement

Budgeting/forecasting

Automated fixed-asset depreciation runs (manual JEs only)

Period close/lock UI (optional future; validations reserved)

## 11. Glossary

Double-entry: System where total debits equal total credits for each transaction.

Natural balance: Typical side (debit/credit) that increases an account type.

Contra-account: Account that offsets another account (e.g., Accumulated Depreciation).

## 12. Diagrams (Architecture, ER, Sequence, State, RBAC Matrix)

System Context / Component Diagram


[Image omitted: image was present in original document]

flowchart LR
  UI[React App] -->|HTTPS/JSON| API[NestJS Accounting API]
  API -->|Prisma| DB[(PostgreSQL)]
  API --> AUD[(Audit Log)]

Conceptual ER Diagram


[Image omitted: image was present in original document]

erDiagram
  Account ||--o{ JournalLine : uses
  JournalEntry ||--|{ JournalLine : has
  JournalEntry ||--o{ LedgerEntry : posts_to
  Account ||--o{ LedgerEntry : aggregates
  Account {
    uuid id
    string code
    string name
    enum type
    uuid parentId
    bool archived
  }
  JournalEntry {
    uuid id
    date date
    string description
    string reference
    enum status
    datetime postedAt
    string postedBy
  }
  JournalLine {
    uuid id
    uuid journalEntryId
    uuid accountId
    decimal debit
    decimal credit
    int lineNumber
  }
  LedgerEntry {
    uuid id
    uuid accountId
    uuid journalEntryId
    date date
    decimal debit
    decimal credit
  }

Sequence: Post Journal Entry


[Image omitted: image was present in original document]

sequenceDiagram
  actor Accountant
  participant UI as React UI
  participant API as NestJS API
  participant DB as PostgreSQL

  Accountant->>UI: Click "Post" on JE
  UI->>API: POST /api/accounting/journal-entries/:id/post
  API->>API: Validate balance, accounts, status=draft
  API->>DB: Begin transaction
  API->>DB: Insert LedgerEntry rows per JE line
  API->>DB: Update JE status=posted, postedAt, postedBy
  API->>DB: Insert AuditLog
  DB-->>API: Commit
  API-->>UI: 200 OK (posted JE)
  UI-->>Accountant: Show success; link to GL

Sequence: Reverse Posted Journal Entry


[Image omitted: image was present in original document]

sequenceDiagram
  actor Accountant
  participant UI as React UI
  participant API as NestJS API
  participant DB as PostgreSQL

  Accountant->>UI: Request reversal with date D2
  UI->>API: POST /api/accounting/journal-entries/:id/reverse { date: D2 }
  API->>API: Fetch JE (must be posted); build reversing lines
  API->>DB: Begin transaction
  API->>DB: Create new JE with negated lines (status=posted)
  API->>DB: Insert LedgerEntries for reversing JE
  API->>DB: Insert AuditLog for reversal
  DB-->>API: Commit
  API-->>UI: 201 Created (reversal JE)

State Diagram: Journal Entry Lifecycle

stateDiagram-v2


[Image omitted: image was present in original document]

[*] --> Draft
  Draft --> Posted: Post
  Posted --> Posted: Read-only
  Posted --> [*]

RBAC Matrix


[Image omitted: image was present in original document]

classDiagram
  class Admin
  class Accountant
  class Manager
  class Auditor
  class Sales

  Admin : CoA CRUD
  Admin : JE post
  Admin : Reports view/export
  Admin : User/Role mgmt

  Accountant : CoA CRUD
  Accountant : JE draft CRUD
  Accountant : JE post/reverse
  Accountant : Reports view/export

  Manager : Reports view
  Manager : No posting

  Auditor : Read-only all
  Auditor : Export allowed

  Sales : Revenue views
  Sales : No writes

Example Account Code Structure (from template)


[Image omitted: image was present in original document]

mindmap
  root((Chart of Accounts))
    Assets 1000-1999
      Current 1000-1099
        1001 Cash - Checking
        1010 Accounts Receivable
      Fixed 1100-1199
        1100 Computer Equipment
        1130 Accumulated Depreciation
    Liabilities 2000-2999
      2001 Accounts Payable
    Equity 3000-3999
      3001 Owner's Equity
    Revenue 4000-4999
      4001 Software Development Revenue
    Expenses 5000-5999
      5100 Salaries & Wages
      5120 Office Rent
      5190 Depreciation Expense

End of Document.
