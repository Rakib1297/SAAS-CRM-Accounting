# MVP

## Core Modules Included in MVP

### CRM Module (Essential subset)

Purpose: Handle all sales activities and pipeline management.

MVP Features:

Leads & Contacts

Add, view, edit, delete leads

Convert lead → account + opportunity

Accounts

Store company/customer info

Link with opportunities and quotes

Opportunities (Deals)

Track sales pipeline via Kanban (stage movement)

Basic pipeline stages: New → Contacted → Proposal → Won/Lost

Quotes

Create and send quotes (simple PDF/email; no e-signature integration yet)

Status flow: Draft → Sent → Accepted/Rejected

Basic Team Management

Create Teams (like Sales East, Sales West)

Assign users to teams

Each team has its own Kanban board

Notifications & Activities

Basic task or follow-up reminders

Event Trigger (Integration)

When Opportunity → “Won”, trigger opportunity.won event for Accounting

With this, your sales team can manage deals, track progress, and close sales in one place.

### Accounting Module (Essential subset)

Purpose: Record financial events from CRM and produce basic financial reports.

MVP Features:

Chart of Accounts (CoA)

Preloaded default accounts (Assets, Liabilities, Revenue, Expense)

Add/edit account manually

Journal Entries

Automatically create draft JE from CRM “Won Deal” event

Manually create journal entries (optional)

Post/reverse JEs with balance validation

General Ledger

View all posted entries per account

Trial Balance

Show total debits = total credits for the period

Basic Reports

Income Statement (P&L)

Balance Sheet (simple version)

User Roles (Access Control)

Accountant: review & post entries

Manager/Admin: full control

Sales: no accounting access

This lets the finance team manage books properly with accurate data coming from CRM events.

## Minimal Technical Architecture for MVP


| Component | Description |
| --- | --- |
| Backend | Node.js (Express/Fastify/NestJS) microservices for CRM and Accounting |
| Frontend | React/Next.js unified dashboard |
| Database | PostgreSQL (multi-tenant via tenantId) |
| Event Bus (simple) | Start with PostgreSQL Outbox + background job (no need for Kafka yet) |
| Auth | JWT or OAuth-based authentication with role-based permissions |
| Deployment | Single server / Dockerized environment |
| Backup | Daily PostgreSQL dump |

## Roles to Include in MVP


| Role | Key Permissions |
| --- | --- |
| Org Admin | Create teams, assign users, configure settings |
| Sales Rep | Manage leads, opportunities, and quotes |
| Sales Manager | View all team data, manage pipelines |
| Accountant | View and post accounting entries |
| Finance Manager | Approve entries and view reports |

## Post-MVP (Future Enhancements)

Once the MVP is stable, you can expand with:

E-signature integration (DocuSign, etc.)

Advanced workflow automation (lead scoring, task triggers)

Multi-currency and tax management

Integrations with payment gateways

Advanced analytics dashboards

Multi-tenant billing & subscription management

Audit logs and approval workflows

## MVP Success Criteria (Operational Readiness)

Your MVP is “ready for office use” when:

The sales team can manage a full pipeline and close deals.

Each “Won” deal automatically reflects revenue in accounting.

Accountants can generate and validate monthly reports (P&L, Balance Sheet).

Admin can manage teams and users without needing backend intervention.

No external Excel tracking is needed for core operations.

# Diagram

### 🧭 1. Context Diagram (System Overview)

Purpose: Show your SaaS in relation to external users and systems.
 Includes:

Actors: Admin, Sales Rep, Accountant, Finance Manager

External systems (optional): Email service, PDF generator, Auth provider

The system (CRM + Accounting) as a single box labeled “SaaS Platform”

👉 Goal: Anyone can see at a glance who interacts with what.

### 🏗️ 2. High-Level Architecture Diagram

Purpose: Show the main components and how they communicate.
 Includes:

Frontend (Next.js Dashboard)

Backend Services (CRM Service, Accounting Service, Auth Service)

Database (PostgreSQL with tenant separation)

Event Bus (Outbox → Worker/Consumer)

Shared APIs (REST or GraphQL)

Optional: File storage or email service

👉 Goal: Demonstrates modular architecture and event-driven flow.

### 🔁 3. Data Flow Diagram (DFD) – Level 0 & Level 1

Purpose: Show how data moves between modules and processes.
 Examples:

Level 0:

Lead created → stored in CRM DB

Lead → Opportunity → Won → Event → Accounting DB updates revenue

Level 1 (more detail):

Opportunity.won → event recorded → background worker picks up → creates Journal Entry

👉 Goal: Clarify how information and automation flow between CRM and Accounting.

### 🧩 4. Use Case Diagram

Purpose: Capture what each role can do.
 Includes:

Actors: Admin, Sales Rep, Accountant, Manager

Use cases: “Create Lead,” “Send Quote,” “View Reports,” etc.

Group use cases under modules (CRM / Accounting / Admin)

👉 Goal: Define user interaction scope clearly.

### 📄 5. ER Diagram (Database Design)

Purpose: Visualize your relational structure.
 Core Tables:

Users, Teams, Leads, Accounts, Opportunities, Quotes

ChartOfAccounts, JournalEntries, Transactions, Reports

Tenant, Role, Permissions

OutboxEvents

👉 Goal: Establish data model and relationships.

### ⚙️ 6. Sequence Diagram (Key Workflows)

Purpose: Show system interactions over time for critical flows.
 Examples:

Lead → Opportunity → Quote → Deal Won → Event → Journal Entry Created

Admin creates team → assigns users → sales rep logs in → adds lead

👉 Goal: Understand inter-service communication and timing.

### 🔒 7. Role-Permission Matrix (Access Control Diagram)

Purpose: Visual mapping of who can access what.
 Example:


| Module | Action | Sales Rep | Sales Manager | Accountant | Admin |
| --- | --- | --- | --- | --- | --- |
| Leads | CRUD | ✅ | ✅ | ❌ | ✅ |
| Journal Entries | View/Post | ❌ | ❌ | ✅ | ✅ |

👉 Goal: Document security model and API access control.

### 🧱 8. Deployment Diagram

Purpose: Show infrastructure setup.
 Includes:

Docker containers (CRM service, Accounting service, DB, Worker)

Network boundaries (Frontend → API → DB)

Backup/Storage components

👉 Goal: Define physical (or virtual) deployment view.

### 🧪 9. Activity or Workflow Diagram

Purpose: Show business logic steps (for automation flows).
 Example:

Opportunity status moves → triggers → event logged → accounting entry created → notification sent

👉 Goal: Validate process correctness and automation sequence.

### 🧮 (Optional Advanced)

If you go deeper post-MVP:

Sequence for event retry mechanism (Outbox pattern)

Multi-tenant schema design diagram

Integration diagram (when adding DocuSign, payment gateways, etc.)

# Context Diagram

- 

config:

layout: dagre

- 

flowchart TD

A1["👤 Org Admin"] -- Manages users & teams --> S1["S1"]

A2["👤 Sales Rep"] -- Manages leads & opportunities --> S1

A3["👤 Sales Manager"] -- Views team pipeline & reports --> S1

A4["👤 Accountant"] -- Posts journal entries & reviews reports --> S1

A5["👤 Finance Manager"] -- Approves financial data --> S1

S1 -- Send notifications --> E1[("✉️ Email Service")]

S1 -- Generate quotes & reports --> E2[("📄 PDF Generator")]

S1 -- Authenticate & authorize users --> E3[("🔐 Auth Provider")]

S1 -- Store data & events --> E4[("🗄️ Database - PostgreSQL")]

A1:::actor

A2:::actor

A3:::actor

A4:::actor

A5:::actor

E1:::external

E2:::external

E3:::external

E4:::external

classDef actor fill:#f4f4f4,stroke:#666,stroke-width:1px,color:#000,font-weight:bold

classDef system fill:#dff0ff,stroke:#007acc,stroke-width:1.5px,color:#000,font-weight:bold

classDef external fill:#fff0d9,stroke:#d18b00,stroke-width:1.5px,color:#000,font-weight:bold


[Image omitted: image was present in original document]

# HIgh Level Architecture

- 

config:

layout: elk

- 

flowchart LR

subgraph subGraph0["Frontend Layer"]

F1["Frontend (Next.js Unified Dashboard)"]

end

subgraph subGraph1["Backend Services"]

B1["CRM Service (Leads, Opportunities, Quotes)"]

B2["Accounting Service (Journal, CoA, Reports)"]

B3["Auth Service (JWT/OAuth + RBAC)"]

end

subgraph subGraph2["Infrastructure Layer"]

DB["PostgreSQL (Multi-tenant Database)"]

EB["Event Bus (PostgreSQL Outbox + Worker)"]

FS["File Storage / Email Service"]

end

F1 -- REST/GraphQL APIs --> B1 & B2

F1 -- Login/Auth --> B3

B1 -- "Opportunity.Won → Event" --> EB

EB -- Consume Event --> B2

B1 --> DB

B2 --> DB

B3 --> DB

B1 -- Send Email / PDF --> FS

B2 -- Send Report / PDF --> FS

F1:::frontend

B1:::backend

B2:::backend

B3:::backend

DB:::infra

EB:::infra

FS:::infra

classDef frontend fill:#e6f7ff,stroke:#007acc,stroke-width:1.5px,color:#000,font-weight:bold

classDef backend fill:#fff5e6,stroke:#d18b00,stroke-width:1.5px,color:#000,font-weight:bold

classDef infra fill:#f0f0f0,stroke:#888,stroke-width:1px,color:#000

classDef external fill:#fff0d9,stroke:#d18b00,stroke-width:1.5px,color:#000,font-weight:bold


[Image omitted: image was present in original document]

# Data Flow Diagram (DFD) – Level 0 & Level 1

graph TD

%% EXTERNAL ENTITIES

A1[Sales Rep / Sales Manager]

A2[Accountant / Finance Manager]

%% PROCESSES

P1[CRM: Manage Leads & Opportunities]

P2[Accounting: Record & Report Financials]

%% DATA STORES

D1[(Database: CRM & Accounting Data)]

D2[(Outbox Events)]

%% FLOW

A1 -->|Create/Update Leads & Opportunities| P1

P1 --> D1

P1 -->|Opportunity Won Event| D2

D2 --> P2

P2 --> D1

A2 -->|View/Approve Reports| P2


[Image omitted: image was present in original document]

graph TD

%% EXTERNAL ENTITIES

SR[Sales Rep]

AM[Finance Manager]

%% PROCESSES

L1[Create Lead]

O1[Convert Lead to Opportunity]

O2[Manage Opportunity Pipeline]

Q1[Generate Quote / Send PDF]

W1[Mark Opportunity as Won]

EV1[Create Outbox Event]

AC1[Accounting Service: Create Journal Entry]

RP1[Generate Reports P&L & Balance Sheet]

%% DATA STORES

DB[(PostgreSQL DB)]

OUT[(Outbox Events)]

%% DATA FLOWS

SR -->|Enter Lead Data| L1

L1 -->|Store Lead| DB

SR -->|Convert Lead| O1

O1 -->|Store Opportunity| DB

SR -->|Update Pipeline| O2

O2 -->|Store Stage| DB

O2 -->|Send Quote| Q1

Q1 --> OUT

W1 -->|Won Opportunity Event| EV1

EV1 -->|Event Data| AC1

AC1 -->|Create JE| DB

AM -->|Request Reports| RP1


[Image omitted: image was present in original document]

RP1 -->|Fetch Data| DB
