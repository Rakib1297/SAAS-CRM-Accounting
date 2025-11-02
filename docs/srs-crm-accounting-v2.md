# Software Requirements Specification (SRS)

## SaaS CRM + Accounting Platform — Hotchpotch Digital

Version: 1.0
Date: 2025-10-25
Owner: Hotchpotch Digital Ltd

## Table of Contents

Introduction

1.1 Purpose

1.2 Scope

1.3 Definitions, Acronyms, Abbreviations

1.4 References

1.5 Overview

Overall Description

2.1 Product Perspective

2.2 Product Goals

2.3 User Classes and Characteristics

2.4 Operating Environment

2.5 Design and Implementation Constraints

2.6 Assumptions and Dependencies

Multi-Tenancy, RBAC, and ACL

3.1 Tenancy Model

3.2 Teams and Isolation

3.3 Roles, Permissions, and Policy Model

3.4 Data Sharing and Grants

3.5 Authentication and SSO

Functional Requirements — CRM

4.1 Core Objects and Lifecycle

4.2 Pipelines, Kanban, and Playbooks

4.3 Activities, Notes, and Communications

4.4 Quotes, CPQ, and E-Signature

4.5 Productivity and Automation

4.6 Reporting and Analytics

4.7 Search and Data Quality

4.8 Integrations (Email, Calendar, CTI, Social, Files, Forms/Webhooks)

Functional Requirements — Accounting

5.1 Chart of Accounts

5.2 Journal Entries and Posting

5.3 General Ledger

5.4 Trial Balance

5.5 Financial Reports (P&L, Balance Sheet; Cash Flow — future)

5.6 Audit Trail and Exports

5.7 Period Close and Lock (future optional)

Cross-Module Integrations (CRM ↔ Accounting)

6.1 Opportunity Won → Revenue Recognition (JE)

6.2 Quote Accepted → Draft Invoicing/JE

6.3 Contacts/Accounts ↔ Accounting Entities

6.4 Eventing and Outbox Pattern

External Interface Requirements

7.1 User Interface (React)

7.2 REST API (NestJS)

7.3 Error Handling, Pagination, Sorting, Filtering

7.4 Webhooks and Public API

Data Requirements

8.1 Data Model and Entities (CRM + Accounting)

8.2 Field-Level Constraints and Validation

8.3 Derived Data and Calculations

8.4 Indexing, Partitioning, and Performance

8.5 Data Privacy and Retention

Non-Functional Requirements

9.1 Security and Compliance

9.2 Performance and Scalability

9.3 Availability, Backup, and DR

9.4 Observability and Operations

9.5 Accessibility and Internationalization

Reporting Specifications

Initialization, Migration, and Seeding

Acceptance Criteria and Test Scenarios

Out of Scope (Initial Release) and Roadmap

Glossary

Diagrams (Architecture, ER, Sequences, States, RBAC Matrix)

Appendices

## 1. Introduction

### 1.1 Purpose

This SRS defines requirements for a multi-tenant SaaS platform combining a configurable CRM with a double-entry Accounting module. It targets small to medium businesses with optimizations for software firms. The document guides backend (NestJS + Prisma), frontend (React), QA, security, and stakeholder teams.

### 1.2 Scope

Included:

CRM: Leads, Opportunities/Deals, Accounts, Contacts, Activities, Notes, Pipelines/Kanban, Playbooks, Quotes, E-signature integration, Email/Calendar sync, CTI hooks, Social integrations, Automation, Reporting, Search, Data Quality, Admin & Customization, SSO.

Accounting: Chart of Accounts, Journal Entries, General Ledger, Trial Balance, P&L, Balance Sheet, Audit logs, CSV exports.

Cross-module integration: Opportunity Won / Quote Signed → accounting entries.

Multi-tenant RBAC, team isolation, ACL, audit logging, and extensibility.

Excluded (initial): AR/AP subledgers, invoicing UI, cash flow statement, budgeting/forecasting, multi-currency accounting, asset schedules, marketplace app store.

### 1.3 Definitions, Acronyms, Abbreviations

ACL: Access Control List

AR/AP: Accounts Receivable/Payable

BS: Balance Sheet

CoA: Chart of Accounts

CRM: Customer Relationship Management

GL: General Ledger

JE: Journal Entry

OIDC: OpenID Connect

P&L: Profit and Loss

RBAC: Role-Based Access Control

RLS: Row-Level Security

RPO/RTO: Recovery Point/Time Objective

SSO: Single Sign-On

TB: Trial Balance

### 1.4 References

Hotchpotch Accounting Module Documentation (Jan 2024)

CRM Foundational Spec (provided)

OWASP ASVS, GDPR, WCAG 2.2 AA

Tech stack: NestJS, Prisma ORM, React, PostgreSQL

### 1.5 Overview

The platform centralizes customer lifecycle management with compliant financial accounting. This SRS includes unified roles and ACLs, multi-tenant architecture, integrated data model, REST APIs, validations, and diagrams.

## 2. Overall Description

### 2.1 Product Perspective

The product is a modular SaaS with two primary subsystems (CRM and Accounting) sharing:

Identity/SSO, RBAC/ACL

Tenant and team constructs

Data platform (PostgreSQL via Prisma)

Event bus for inter-module workflows

Common UI shell and component library

### 2.2 Product Goals

Centralize customer and financial data

Enforce double-entry accuracy

Deliver team-isolated CRM pipelines

Provide real-time, role-appropriate insights

Support integrations for communications and signatures

Ensure security, privacy, and compliance by design

### 2.3 User Classes and Characteristics

Org Admin: Tenant-wide setup, SSO, teams, roles, fields, integrations; full read/write across modules

Sales Manager: Team-scoped pipeline/analytics management; cannot change accounting data

Sales Rep/Agent: Team-scoped CRM records; limited exports

Accountant: Full accounting operations and reporting; limited CRM read

Finance Manager: Accounting reports, JE posting, period controls

Auditor: Read-only across CRM and Accounting; export and audit logs

Viewer: Read-only to explicitly granted objects

Custom Roles: Supported with granular permissions assignment

### 2.4 Operating Environment

Backend: NestJS (Node.js LTS), Prisma ORM, PostgreSQL

Frontend: React (modern browsers: Chrome, Firefox, Safari, Edge)

Integrations: OAuth/OIDC SSO, IMAP/SMTP, Microsoft Graph/Google APIs

Hosting: Cloud, HTTPS/TLS everywhere

### 2.5 Design and Implementation Constraints

Multi-tenancy with strict isolation

Posted accounting entries are immutable; reversals required

UTC storage for timestamps; tenant/user locale display

ACID transactions for posting and critical workflows

Scalability for team-based pipeline boards and GL queries

### 2.6 Assumptions and Dependencies

Single legal entity per tenant for accounting (initial)

CRM supports multi-currency display; accounting initial currency is single (system currency)

Accurate time via NTP; services communicate over secure channels

## 3. Multi-Tenancy, RBAC, and ACL

### 3.1 Tenancy Model

Each tenant (organization) has isolated data via tenant_id on all rows.

Optional PostgreSQL RLS policies; mandatory application-level scoping.

Data residency configurable per tenant region (future: EU/US).

### 3.2 Teams and Isolation

Teams belong to a tenant; users can be members of multiple teams.

CRM data (Leads, Opportunities, Activities, Notes, Quotes) is private to the owning team by default.

Cross-team visibility via explicit sharing/grants.

Accounting data is tenant-wide; access controlled by role permissions.

### 3.3 Roles, Permissions, and Policy Model

System roles: ORG_ADMIN, SALES_MANAGER, SALES_REP, ACCOUNTANT, FINANCE_MANAGER, AUDITOR, VIEWER, CUSTOM

Permissions grouped by resource/action:

CRM: leads, opportunities, accounts, contacts, notes, activities, quotes, pipelines, playbooks, automation, inbox, calendar

Accounting: accounts (CoA), journal_entries, ledger, trial_balance, reports, periods, audit_logs

Admin: users, teams, roles, fields, integrations, webhooks, data_quality, search, exports

Policy evaluation:

Allow if role grants permission AND row tenant_id matches AND team/ACL rules pass

Deny by default (principle of least privilege)

Example permissions:

SALES_REP: leads/opportunities read|write within team; cannot delete others’ unless owner or granted

SALES_MANAGER: team-wide manage pipelines/playbooks; bulk moves; reporting

ACCOUNTANT: full accounting write (except destructive on posted JEs), reports, exports

AUDITOR: read-only everywhere + audit logs + exports

ORG_ADMIN: manage roles, teams, SSO, fields, integrations

### 3.4 Data Sharing and Grants

Sharing model per object:

Owner (userId) and teamId columns

Optional object_shares table: object_type, object_id, grantee_type (user/team), grantee_id, permissions (rwx)

Defaults: CRM objects are “Private to team”; Accounting objects “Tenant-wide by role”

Explicit sharing required for cross-team collaboration

### 3.5 Authentication and SSO

OAuth 2.0 / OIDC: Google, Microsoft, Okta

MFA supported via identity provider

API tokens (OAuth client credentials) for integrations/webhooks

JWT access tokens; short-lived; refresh via IdP

SCIM user provisioning (future)

## 4. Functional Requirements — CRM

### 4.1 Core Objects and Lifecycle

Leads: capture, deduplicate, qualify, and convert to Account + Contact(s) + Opportunity

Accounts & Contacts: organization and people records; may be created independent of Leads

Opportunities: monetary value, currency, weighted value, stage, probability, expected close date

Notes: rich-text with @mentions, attachments

Activities: emails, calls, meetings, tasks; custom types; timeline on records

Audit Trail: full CRUD and stage-change history

Key Requirements:

LEAD-001: Lead capture via UI, imports, forms/webhooks; dedupe by email/phone/domain

LEAD-002: Convert Lead → creates Account, Contact(s), Opportunity; preserves links; audit log entry

OPP-001: Multiple pipelines per team; Kanban move with validations

OPP-002: Playbooks enforce checklist/required fields before advancing stage

NOTE-001: Notes: rich text, mentions, attachments; permissions inherit from parent object

ACT-001: Activities log with polymorphic links: linkedObjectType/Id

CURR-001: Opportunity currency support and weighted amount (amount × probability)

### 4.2 Pipelines, Kanban, and Playbooks

PIPE-001: Create pipelines with stages; team-scoped; inline edit with permissions

PIPE-002: WIP limits optional per stage; displayed on Kanban

PB-001: Playbooks per stage: checklist items, required fields; must satisfy before move

BOARD-001: Board actions: add Opportunity, inline lead link, view amount/owner/age-in-stage

BOARD-002: Bulk moves with validation; rollback on failures

### 4.3 Activities, Notes, and Communications

EMAIL-001: Two-way email sync (IMAP/SMTP); threading and templates; messages appear in timelines

CAL-001: Bi-directional calendar sync (iCalendar; Microsoft 365/Google); create/view from records

CTI-001: Click-to-call and call logging via CTI provider webhooks

SOC-001: Social integrations (FB/IG, LinkedIn, X, WhatsApp Business) via connectors (future phased rollout)

FILES-001: Files via Google Drive/OneDrive/local uploads; links on records

### 4.4 Quotes, CPQ, and E-Signature

QUOTE-001: Create proposals from Opportunity; total, currency, tax, itemization (simple CPQ)

SIGN-001: Send for signature via DocuSign/Adobe Sign; track envelope status; store signed PDF URL

QUOTE-STATE-001: Quote states: Draft → Sent → Viewed → Accepted/Rejected → Signed

### 4.5 Productivity and Automation

TASK-001: Tasks & SLAs: queues, recurring tasks, SLA timers and alerts

AUTO-001: No-code workflows: lead assignment, stage progression, notifications

SEQ-001: Sequences/cadences for outreach: emails, tasks, delays

TMPL-001: Templates for email and notes; variables for personalization

### 4.6 Reporting and Analytics

RPT-CRM-001: Dashboards: pipeline, forecast, activity, revenue by source; scoped by team and time

ATTR-001: Attribution: first/last touch; UTM tracking

EXP-CRM-001: CSV export, API access, BI connectors

### 4.7 Search and Data Quality

SEARCH-001: Global search across Leads, Opportunities, Accounts, Contacts, Quotes, Activities, Notes

DEDUPE-001: Deduplication by configurable rules; Merge records with conflict resolution

VALID-001: Validation rules per field; conditional required fields via playbooks

ENRICH-001: Data enrichment hooks for third-party providers (future)

### 4.8 Integrations

Forms & Webhooks: hosted forms; inbound webhooks to create/update records

Inbox/Email: OAuth for mailbox access; template and send

Calendar: OAuth to providers; ICS import/export

Telephony: CTI webhooks for call logs; click-to-call deep links

Social: OAuth connectors; limited MVP scope

Files: OAuth to Drive/OneDrive; file picker and link storage

## 5. Functional Requirements — Accounting

### 5.1 Chart of Accounts (CoA)

Types: Asset (1000–1999), Liability (2000–2999), Equity (3000–3999), Revenue (4000–4999), Expense (5000–5999)

Unique 4-digit codes; hierarchical parent-child; archive instead of delete when activity exists

Contra-accounts reduce presentation (e.g., 1130 Accumulated Depreciation)

### 5.2 Journal Entries (JE) and Posting

JE header: date, description, reference (unique if provided), status draft|posted

Lines: accountId, debit or credit (> 0, not both), lineNumber, optional description

Validation: sum(debits) == sum(credits); no archived accounts; date not in locked period (future)

Posted JEs immutable; create reversing JEs to correct

### 5.3 General Ledger (GL)

Per-account ledger view with date range; opening balance; running balance using natural side rules

Search by description/reference; CSV export

### 5.4 Trial Balance (TB)

As-of date; totals for debits and credits must match; filter by account type; include-zero optional

### 5.5 Financial Reports

Profit & Loss: Revenue (4xxx) and Expenses (5xxx), grouped by hierarchy; net income

Balance Sheet: Assets (1xxx), Liabilities (2xxx), Equity (3xxx); Assets = Liabilities + Equity; retained earnings from cumulative net income or closing entries

Cash Flow: future

### 5.6 Audit Trail and Exports

Immutable audit logs: CoA changes, JE create/update/delete drafts, postings, reversals

CSV exports for GL, TB, P&L, BS; stream for large datasets

### 5.7 Period Close and Lock (optional future)

Month/period lock by Accountant/Admin; prevent posting into locked periods; unlock with reason and audit

When Opportunity transitions to “Won”:

Option A (default): Create a draft Journal Entry (not posted) in Accounting with lines:

Dr Accounts Receivable (1010) or Cash (1001) if paid

Cr Revenue account (e.g., 4001 Software Development Revenue)

Accountant reviews and posts

Mapping:

Opportunity.currency → accounting currency (if single-currency, convert or reject if mismatch)

Amount → JE value; revenue account derived from product/service category or pipeline defaults

Upon Quote “Accepted/Signed”:

Create Draft JE as above, or place “Invoice Required” task for Accountant

Attach reference: quoteId, signatureEnvelopeId, signedPdfUrl in JE metadata

CRM Account and Contacts serve as “customer master”

Accounting JEs store optional crmAccountId/contactId for reference

No AR subledger in MVP; revenue linkage via reference fields

### 6.4 Eventing and Outbox Pattern

Domain events emitted on state changes (Lead Converted, Opportunity Won, Quote Signed, JE Posted)

Outbox table per service; background dispatcher to event bus (e.g., Kafka/NATS/SQS)

Consumer services create side-effects (e.g., JE drafts) idempotently

## 7. External Interface Requirements

### 7.1 User Interface (React)

Global frame: top app bar (search, command palette, user/team switcher), left nav rail

Primary nav: Home, Leads, Opportunities, Accounts, Contacts, Quotes, Inbox, Calendar, Automation, Reports, Admin, Accounting

Secondary nav tabs per module: Details, Activity, Notes, Playbook, Files, Emails, Quotes; Accounting: CoA, Journal, Ledger, Trial Balance, Reports, Audit

Right context panel for quick view/edit; drawers for create/edit actions

WCAG 2.2 AA focus states and keyboard paths

### 7.2 REST API (NestJS)

Base Path: /api/v1

CRM

Leads: GET/POST/PUT/DELETE /crm/leads; POST /crm/leads/:id/convert

Opportunities: GET/POST/PUT/DELETE /crm/opportunities; POST /crm/opportunities/:id/move-stage

Accounts: GET/POST/PUT/DELETE /crm/accounts

Contacts: GET/POST/PUT/DELETE /crm/contacts

Activities: GET/POST/PUT/DELETE /crm/activities

Notes: GET/POST/PUT/DELETE /crm/notes

Pipelines: GET/POST/PUT/DELETE /crm/pipelines; GET/POST/PUT/DELETE /crm/pipelines/:id/stages

Playbooks: GET/POST/PUT/DELETE /crm/playbooks

Quotes: GET/POST/PUT/DELETE /crm/quotes; POST /crm/quotes/:id/send; GET /crm/quotes/:id/status

Signatures: POST /crm/signatures/:quoteId/send; GET /crm/signatures/:id/callback (webhook)

Inbox (Email): GET/POST /crm/inbox/messages; POST /crm/inbox/connect

Calendar: GET/POST /crm/calendar/events; POST /crm/calendar/connect

Automation: GET/POST/PUT/DELETE /crm/automation/flows; POST /crm/automation/flows/:id/trigger

Search: GET /crm/search?q=

Exports: GET /crm/exports?type=&filters=

Accounting

CoA: GET/POST/PUT/DELETE /accounting/chart-of-accounts

Journal Entries: GET/POST/PUT/DELETE /accounting/journal-entries; POST /accounting/journal-entries/:id/post; POST /:id/reverse

Ledger: GET /accounting/ledger?accountId=&dateFrom=&dateTo=&q=&page=&pageSize=

Trial Balance: GET /accounting/trial-balance?asOfDate=&accountType=&includeZero=

Reports: GET /accounting/reports/profit-loss?dateFrom=&dateTo=; GET /accounting/reports/balance-sheet?asOfDate=

Audit: GET /accounting/audit-logs

Admin

Tenants: GET /admin/tenant

Users & Teams: GET/POST/PUT/DELETE /admin/users, /admin/teams, /admin/team-members

Roles & Permissions: GET/POST/PUT/DELETE /admin/roles, /admin/role-assignments

Fields & Layouts: GET/POST/PUT/DELETE /admin/fields, /admin/layouts

Integrations: GET/POST/PUT/DELETE /admin/integrations

SSO: GET/POST /admin/sso/providers

Webhooks: GET/POST/PUT/DELETE /admin/webhooks

Standards

All endpoints require Authorization: Bearer <token>

Responses: { data, meta } for lists; { data } for single; errors { error: { code, message, details? } }

Pagination: page (>=1), pageSize (default 25, max 200)

Sorting: sort=field:asc|desc (whitelisted)

Filtering: by fields, dates, status, teamId, ownerId

### 7.3 Error Handling, Pagination, Sorting, Filtering

Error codes e.g., JE_UNBALANCED, ACCOUNT_ARCHIVED, PERIOD_LOCKED, ACL_DENIED, PLAYBOOK_BLOCKED, DEDUPE_CONFLICT

Validation errors include field-level details; 422 Unprocessable Entity for business rule failures

### 7.4 Webhooks and Public API

Outbound webhooks on key events: lead.converted, opportunity.won, quote.signed, email.received, calendar.event.created, accounting.je.posted

Public OAuth 2.0 for third-party apps; scopes aligned with resources

## 8. Data Requirements

### 8.1 Data Model and Entities (CRM + Accounting)

Core Multi-tenant Entities (subset):

Tenant: id, name, region, settings

Team: id, tenantId, name

User: id, tenantId, identityId, email, name, status

Role, RoleAssignment: roleId, userId, teamId?, tenantId, permissions

Share: objectType, objectId, granteeType (user/team), granteeId, permissions

CRM

Lead: id, tenantId, teamId, ownerId, status, source, companyName, contactName, email, phone, designation, createdAt

Account: id, tenantId, name, domain, industry, billingAddress

Contact: id, tenantId, accountId, fullName, designation, email, phone

Opportunity: id, tenantId, teamId, accountId, amount, currency, stage, probability, expectedClose, ownerId, createdAt, wonAt?

OpportunityContact: id, opportunityId, contactId, role

Activity: id, tenantId, type, timestamp, linkedObjectType, linkedObjectId, ownerId, payload

Note: id, tenantId, objectType, objectId, body, createdBy, createdAt

Pipeline: id, tenantId, teamId, name

Stage: id, pipelineId, name, order, wipLimit?

Playbook: id, pipelineId, stageId, checklist(json), requiredFields(json)

Quote: id, tenantId, opportunityId, total, currency, tax, status, items(json)

SignatureEnvelope: id, tenantId, quoteId, provider, status, signedPdfUrl, providerMeta(json)

Accounting

Account (CoA): id, tenantId, code, name, type, parentId, archived, createdAt, updatedAt

JournalEntry: id, tenantId, date, description, reference, status, postedAt, postedBy, source(json: {type, crmRefs})

JournalLine: id, tenantId, journalEntryId, accountId, debit, credit, description, lineNumber

LedgerEntry: id, tenantId, accountId, journalEntryId, date, debit, credit, createdAt

AuditLog: id, tenantId, entity, entityId, action, actorId, timestamp, before, after, reason

Period (future): id, tenantId, year, month, locked, lockedAt, lockedBy

### 8.2 Field-Level Constraints and Validation

tenantId required on all rows

teamId required on CRM team-scoped objects

Account.code: ^[0-9]{4}$ unique per tenant

JE lines: exactly one of debit/credit > 0; totals must balance on post

Playbook validation: checklists done and requiredFields present before stage advance

Deduplication: unique constraints or pre-save checks for email/phone/domain combos

### 8.3 Derived Data and Calculations

Opportunity weightedValue = amount × probability

GL running balances per account by natural side

TB totals debits == credits

P&L and BS derived from posted JEs within date filters

Retained earnings from cumulative net income (or via explicit closing entry)

### 8.4 Indexing, Partitioning, and Performance

Common indexes: (tenantId), (tenantId, teamId), (tenantId, createdAt)

CRM: Opportunity (tenantId, teamId, stage, ownerId), Lead (tenantId, status), Activity (tenantId, linkedObjectType, linkedObjectId, timestamp)

Accounting: Account (tenantId, code), JournalEntry (tenantId, date, status), LedgerEntry (tenantId, accountId, date)

Consider partitioning LedgerEntry by tenantId and/or month for scale

### 8.5 Data Privacy and Retention

PII classification for Contacts/Users; configurable retention policies

Right to erasure workflows (GDPR) where legally permissible (accounting records may be exempt)

Encrypted at rest and in transit; secrets managed securely

## 9. Non-Functional Requirements

### 9.1 Security and Compliance

OWASP ASVS-aligned controls; secure coding with Prisma parameterization

SSO (OAuth/OIDC), MFA via IdP

RBAC/ACL least privilege; audit logging for key actions

GDPR principles; DPA, SCCs where applicable

WCAG 2.2 AA for UI

### 9.2 Performance and Scalability

SLOs: p95 page load < 2.5s; uptime 99.9%

GL yearly query (≤100k lines) < 2s p95; JE posting (≤200 lines) < 1s p95

Kanban operations (drag/move) < 300ms client response

### 9.3 Availability, Backup, and DR

Nightly encrypted backups; RPO ≤ 5 min (PITR where supported); RTO ≤ 1 hr

Multi-AZ database deployment; health checks and graceful degradation

### 9.4 Observability and Operations

Structured logs with tenantId/userId; metric dashboards; trace spans for critical flows

Alerting on error rate spikes, queue backlogs, posting failures

### 9.5 Accessibility and Internationalization

Keyboard navigation; ARIA roles; color contrast compliance

Multi-currency display in CRM; accounting single-currency initially

Time zone display per user; UTC storage

## 10. Reporting Specifications

CRM

Pipeline health: counts, amounts by stage and team; stage duration

Forecast: weighted pipeline by month

Activity: calls/emails/meetings per rep; SLA compliance

Revenue by source: UTM campaign attribution

Accounting

Trial Balance: as-of date; totals validate equality

P&L: period-based; hierarchy grouping

Balance Sheet: as-of date; Assets = Liabilities + Equity

Exports: CSV of GL, TB, P&L, BS with applied filters

## 11. Initialization, Migration, and Seeding

Tenant onboarding: create org, default roles, one default team

CRM: import leads/accounts/contacts via CSV; dedupe rules

Accounting: seed software-firm CoA template (1000–5999); create opening balance JE

Configure SSO and integrations post-onboarding

## 12. Acceptance Criteria and Test Scenarios

CRM

Lead conversion creates Account, Contact, Opportunity; audit trail present

Playbook blocks stage move until checklist complete and required fields present

Kanban bulk move partially applies only if all pass; otherwise rollback with reasons

Email sync pulls new threads; messages linked to relevant records

Quote sent and signature status reflected within 60s via webhook

Accounting

Creating duplicate CoA code returns 409

Posting unbalanced JE returns 422 with differences

Posted JE immutable; reversal creates balanced opposite lines

GL running balance equals computed totals

TB totals debits == credits; mismatches never occur under constraints

Cross-Module

Opportunity Won triggers Draft JE with correct accounts and amounts

Quote Signed attaches signedPdfUrl in JE source metadata

ACL enforcement: user outside team cannot view other team’s opportunities

Security and Performance

No token → 401; insufficient permission → 403

GL query (100k lines) < 2s p95; JE post (200 lines) < 1s p95

Accessibility keyboard paths verified on list, detail, and Kanban

## 13. Out of Scope (Initial Release) and Roadmap

Out of Scope (MVP)

AR/AP subledgers and invoicing UI

Cash Flow Statement

Budgeting/Forecasting

Automated asset depreciation schedules

Marketplace/app store

Multi-currency accounting and revaluation

Roadmap

Period close/lock UI

Multi-currency accounting with FX revaluation

Invoicing with payments and AR aging

Advanced analytics and forecasting

Marketplace and custom app hooks

## 14. Glossary

Lead: Unqualified prospect

Opportunity: Potential deal with value and stage

Playbook: Stage-specific checklist and required fields policy

Journal Entry: Balanced accounting transaction composed of lines

Ledger: Account-wise list of entries with balances

ACL: Object-level grants defining who can access what

## 15. Diagrams (Architecture, ER, Sequences, States, RBAC Matrix)

Architecture (SaaS, Multi-tenant)

flowchart LR
  subgraph Client
    UI[React App]
    Mobile[Mobile Apps (future)]
  end
  subgraph SaaS Backend
    API[NestJS API Gateway]
    CRM[CRM Service]
    ACC[Accounting Service]
    AUTH[SSO/OIDC Adapter]
    WF[Automation/Workflow]
    OUTBOX[(Outbox)]
    BUS[(Event Bus)]
  end
  DB[(PostgreSQL)]
  OBJ[(Object Storage: files/signatures)]
  EXT[External Providers: Email, Calendar, CTI, DocuSign/Adobe Sign]

  UI -->|HTTPS/JSON| API
  API --> AUTH
  API --> CRM
  API --> ACC
  CRM --> OUTBOX
  ACC --> OUTBOX
  OUTBOX --> BUS
  CRM -->|Prisma| DB
  ACC -->|Prisma| DB
  CRM --> OBJ
  API --> EXT

Unified ER Diagram (Core CRM + Accounting)

erDiagram
  Tenant ||--o{ Team : has
  Tenant ||--o{ User : has
  Team ||--o{ RoleAssignment : "role per team"
  User ||--o{ RoleAssignment : "user roles"
  RoleAssignment {
    uuid id
    uuid tenantId
    uuid userId
    uuid teamId
    string role
    json permissions
  }
  Share {
    uuid id
    uuid tenantId
    string objectType
    uuid objectId
    string granteeType
    uuid granteeId
    string permissions
  }

  %% CRM
  Tenant ||--o{ Lead : has
  Team ||--o{ Lead : owns
  Lead {
    uuid id
    uuid tenantId
    uuid teamId
    uuid ownerId
    string status
    string source
    string companyName
    string contactName
    string email
    string phone
    string designation
    datetime createdAt
  }
  Tenant ||--o{ Account : has
  Account {
    uuid id
    uuid tenantId
    string name
    string domain
    string industry
    string billingAddress
  }
  Tenant ||--o{ Contact : has
  Account ||--o{ Contact : has
  Contact {
    uuid id
    uuid tenantId
    uuid accountId
    string fullName
    string designation
    string email
    string phone
  }
  Tenant ||--o{ Opportunity : has
  Team ||--o{ Opportunity : owns
  Account ||--o{ Opportunity : has
  Opportunity {
    uuid id
    uuid tenantId
    uuid teamId
    uuid accountId
    decimal amount
    string currency
    string stage
    int probability
    date expectedClose
    uuid ownerId
    datetime createdAt
    datetime wonAt
  }
  Opportunity ||--o{ OpportunityContact : has
  Contact ||--o{ OpportunityContact : links
  OpportunityContact {
    uuid id
    uuid opportunityId
    uuid contactId
    string role
  }
  %% Activities & Notes
  Tenant ||--o{ Activity : has
  Activity {
    uuid id
    uuid tenantId
    string type
    datetime timestamp
    string linkedObjectType
    uuid linkedObjectId
    uuid ownerId
    json payload
  }
  Tenant ||--o{ Note : has
  Note {
    uuid id
    uuid tenantId
    string objectType
    uuid objectId
    string body
    uuid createdBy
    datetime createdAt
  }
  %% Pipelines & Playbooks
  Team ||--o{ Pipeline : has
  Pipeline ||--o{ Stage : has
  Pipeline {
    uuid id
    uuid tenantId
    uuid teamId
    string name
  }
  Stage {
    uuid id
    uuid pipelineId
    string name
    int order
    int wipLimit
  }
  Stage ||--o{ Playbook : has
  Playbook {
    uuid id
    uuid pipelineId
    uuid stageId
    json checklist
    json requiredFields
  }
  %% Quotes & Signatures
  Opportunity ||--o{ Quote : has
  Quote ||--o{ SignatureEnvelope : has
  Quote {
    uuid id
    uuid tenantId
    uuid opportunityId
    decimal total
    string currency
    decimal tax
    string status
    json items
  }
  SignatureEnvelope {
    uuid id
    uuid tenantId
    uuid quoteId
    string provider
    string status
    string signedPdfUrl
    json providerMeta
  }

  %% Accounting
  Tenant ||--o{ AccountCOA : has
  AccountCOA {
    uuid id
    uuid tenantId
    string code
    string name
    enum type
    uuid parentId
    bool archived
    datetime createdAt
    datetime updatedAt
  }
  Tenant ||--o{ JournalEntry : has
  JournalEntry ||--|{ JournalLine : has
  AccountCOA ||--o{ JournalLine : used_by
  JournalEntry ||--o{ LedgerEntry : posts_to
  AccountCOA ||--o{ LedgerEntry : aggregates

  JournalEntry {
    uuid id
    uuid tenantId
    date date
    string description
    string reference
    enum status
    datetime postedAt
    uuid postedBy
    json source
  }
  JournalLine {
    uuid id
    uuid tenantId
    uuid journalEntryId
    uuid accountId
    decimal debit
    decimal credit
    string description
    int lineNumber
  }
  LedgerEntry {
    uuid id
    uuid tenantId
    uuid accountId
    uuid journalEntryId
    date date
    decimal debit
    decimal credit
    datetime createdAt
  }

Sequence: Lead → Opportunity → Quote → Signature → Draft JE

sequenceDiagram
  actor Rep as Sales Rep
  participant CRM as CRM Service
  participant SIGN as E-Sign Provider
  participant ACC as Accounting Service

  Rep->>CRM: Create Lead / Convert to Opportunity
  Rep->>CRM: Create Quote from Opportunity
  Rep->>CRM: Send Quote for Signature
  CRM->>SIGN: Create Envelope (DocuSign/Adobe)
  SIGN-->>CRM: Webhook: envelope.signed (signedPdfUrl)
  CRM->>CRM: Update Quote status = Signed
  CRM->>ACC: Emit event quote.signed(opportunityId,total,currency,refs)
  ACC->>ACC: Create Draft JE (Dr AR/Cash, Cr Revenue)
  ACC-->>CRM: JE reference stored on Opportunity/Quote

Sequence: Opportunity Won → Draft JE

sequenceDiagram
  actor Rep
  participant CRM
  participant ACC

  Rep->>CRM: Move Opportunity to "Won"
  CRM->>ACC: Emit event opportunity.won(amount,currency,accountRefs)
  ACC->>ACC: Create Draft JE (Dr AR, Cr Revenue)
  ACC-->>Rep: JE visible to Accountant for posting

State Diagram: Opportunity Pipeline with Playbooks

stateDiagram-v2
  [*] --> Qualification
  Qualification --> Discovery: PlaybookDone
  Discovery --> Proposal: PlaybookDone
  Proposal --> Negotiation: PlaybookDone
  Negotiation --> Won: PlaybookDone
  Negotiation --> Lost: MarkLostReason
  Won --> [*]
  Lost --> [*]
  state PlaybookGuard <<choice>>

State Diagram: Journal Entry Lifecycle

stateDiagram-v2
  [*] --> Draft
  Draft --> Posted: Post (balanced)
  Posted --> Posted: Read-only
  Posted --> [*]
  Draft --> [*]: Delete
  Posted --> Reversed: Create Reversal
  Reversed --> [*]

RBAC Matrix (Summary)

classDiagram
  class ORG_ADMIN {
    +All Admin & Setup
    +All CRM & Accounting Read/Write
  }
  class SALES_MANAGER {
    +Pipeline/Playbook Manage
    +Team CRM Read/Write
    -Accounting Write
  }
  class SALES_REP {
    +Team CRM Read/Write (own)
    -Accounting Write
  }
  class ACCOUNTANT {
    +Accounting CoA/JE/Reports
    +View CRM Accounts/Opportunities
  }
  class FINANCE_MANAGER {
    +Accounting Reports/Posting
    +Exports
  }
  class AUDITOR {
    +Read-only All + Audit Logs
  }
  class VIEWER {
    +Read-only Shared
  }

Kanban UI Layout (Concept)

flowchart LR
  Filters[Filters]
  Board[Kanban Board]
  Drawer[Right Context Drawer]
  Filters --> Board
  Board --> Drawer
  subgraph Board
    Q[Qualification] --- D[Discovery] --- P[Proposal] --- N[Negotiation] --- W[Won] --- L[Lost]
  end

## 16. Appendices

A. Example Mapping: Opportunity Won → Draft JE

For Software Development projects:

Dr Accounts Receivable (1010) amount = opportunity.amount

Cr Software Development Revenue (4001) amount = opportunity.amount

reference = OPP-{opportunityId}; source.crmRefs = { opportunityId, accountId }

B. Sample Chart of Accounts (excerpt)

1001 Cash - Checking

1010 Accounts Receivable

1100 Computer Equipment

1130 Accumulated Depreciation

2001 Accounts Payable

3001 Owner’s Equity

4001 Software Development Revenue

5002 Subcontractor Costs

5100 Salaries & Wages

5120 Office Rent

5190 Depreciation Expense

C. JSON “Control” Prompt for External ERD Renderer (CRM subset)

{
  "task":"Render ERD",
  "style":{"notation":"crows_foot","size":"3840x2160","background":"white","font_family":"Inter","legend":true},
  "entities":[
    {"name":"Account","attributes":["id PK","name","domain","industry","billingAddress"]},
    {"name":"Contact","attributes":["id PK","accountId FK","fullName","designation","email","phone"]},
    {"name":"Lead","attributes":["id PK","status","source","companyName","contactName","email","phone","designation","ownerId","createdAt"]},
    {"name":"Opportunity","attributes":["id PK","accountId FK","amount","currency","stage","probability","expectedClose","ownerId","createdAt"]},
    {"name":"OpportunityContact","attributes":["id PK","opportunityId FK","contactId FK","role"]},
    {"name":"Activity","attributes":["id PK","type","timestamp","linkedObjectType","linkedObjectId","ownerId"]},
    {"name":"Note","attributes":["id PK","objectType","objectId","body","createdBy","createdAt"]},
    {"name":"Quote","attributes":["id PK","opportunityId FK","total","currency","tax","status"]},
    {"name":"SignatureEnvelope","attributes":["id PK","quoteId FK","provider","status","signedPdfUrl"]},
    {"name":"Pipeline","attributes":["id PK","teamId","name"]},
    {"name":"Playbook","attributes":["id PK","pipelineId FK","stage","checklist","requiredFields"]}
  ],
  "relationships":[
    {"from":"Account","to":"Contact","cardinality":"1_to_many"},
    {"from":"Account","to":"Opportunity","cardinality":"1_to_many"},
    {"from":"Opportunity","to":"OpportunityContact","cardinality":"1_to_many"},
    {"from":"Contact","to":"OpportunityContact","cardinality":"1_to_many"},
    {"from":"Lead","to":"Opportunity","cardinality":"optional_to_many","label":"converts_to"},
    {"from":"Opportunity","to":"Activity","cardinality":"1_to_many"},
    {"from":"Opportunity","to":"Note","cardinality":"1_to_many"},
    {"from":"Lead","to":"Note","cardinality":"1_to_many"},
    {"from":"Opportunity","to":"Quote","cardinality":"1_to_many"},
    {"from":"Quote","to":"SignatureEnvelope","cardinality":"1_to_many"},
    {"from":"Pipeline","to":"Playbook","cardinality":"1_to_many"}
  ],
  "layout":{"clusters":{"left":["Lead","Account","Contact"],"center":["Opportunity","OpportunityContact"],"right":["Quote","SignatureEnvelope"],"top":["Pipeline","Playbook"],"bottom":["Activity","Note"]}},
  "export":{"formats":["png","pdf"],"dpi":300}
}

D. API Error Codes (examples)

ACL_DENIED, AUTH_REQUIRED, INVALID_PAYLOAD, DEDUPE_CONFLICT

PLAYBOOK_BLOCKED, STAGE_INVALID, WIP_LIMIT_EXCEEDED

JE_UNBALANCED, ACCOUNT_ARCHIVED, PERIOD_LOCKED, DUPLICATE_REFERENCE

E. Security Controls Checklist (excerpt)

Input validation and output encoding

CSRF protection for web

Secret rotation and least-privilege DB creds

Audit log tamper detection

End of Document.
