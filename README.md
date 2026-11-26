# Shiksha Nigrani (शिक्षा निगरानी)
### Complete End-to-End Civic Accountability and Public Intelligence Platform
**Tagline:** *"Every Issue. Every Authority. Every Action. Accountable."*

---

## 1. Executive Summary & Purpose

**Shiksha Nigrani** is an independent, nonpartisan, citizen-led public accountability initiative initially dedicated to government schools in Bihar, India.

It helps citizens:
1. **Discover** official UDISE+ public information about government schools.
2. **Report** physical infrastructure deficits with private evidence storage and human moderation.
3. **Participate** in authenticated community priority polls.
4. **Track** independent multi-tier verification of reported conditions.
5. **Identify** the specific public authority (DEO/BEO/SMC) statutorily responsible for addressing each issue.
6. **Track** official representations, response deadlines, and state grievance portal reference numbers (such as Bihar Sahyog).
7. **Independently verify** whether a reported problem has actually been resolved before marking it closed.
8. **Examine** documented public commitments and legislative activities of elected representatives (MLAs/MPs).
9. **Understand** how public contributions are collected and spent through a formula-enforced limited advance funding model.

---

## 2. Technology Architecture

- **Backend:** FastAPI (Python 3.11 / 3.14 compatible), Pydantic v2, SQLAlchemy 2.0, Alembic migrations.
- **Database:** PostgreSQL 16 with PostGIS extension for relational and spatial queries (SQLite compatible for local testing).
- **Security:** Bcrypt password hashing, JWT bearer tokens, role-based access control (11 distinct system roles), EXIF metadata stripping, dual-tier evidence storage.
- **Storage:**
  - *Private Evidence Vault:* Raw photos, videos, and documents sealed from public access.
  - *Public Media Derivatives:* Human-reviewed, EXIF-stripped, and redacted derivatives.
- **Frontend:** Responsive, mobile-first Web Client with Tailwind CSS, Lucide icons, and Next.js / TypeScript structure.
- **Orchestration:** Multi-container Docker Compose.

---

## 3. Quick Start & Execution Commands

### Prerequisites
- Python 3.11+ installed.
- Docker & Docker Compose (optional for containerized deployment).

### Local Execution (Windows PowerShell)

```powershell
# 1. Clone / Navigate to workspace
cd "d:\Siksha Nigrani"

# 2. Run Database Migrations
.\run.ps1 migrate

# 3. Seed Patna Pilot Baseline Data (3 pilot schools, authorities, categories, initial budget)
.\run.ps1 seed

# 4. Execute Full Automated Test Suite (48 automated tests across 15 suites)
.\run.ps1 test

# 5. Start Application Server
.\run.ps1 start
```

Once running:
- **Web Platform:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- **Interactive Swagger API Docs:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc Documentation:** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
- **System Health Check:** [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

---

## 4. Default Seed Credentials (Development & Pilot Test)

| Role | Mobile / Identifier | Password | Access Scope |
|---|---|---|---|
| **Central Coordinator / Super Admin** | `9876543210` | `AdminPass2026!` | Verification Queue, Liaison, Budgets, Users, Audit Logs |
| **Registered Citizen Tester** | `9876500001` | `CitizenPass2026!` | Report Submission, Private Dashboard, Community Voting |

---

## 5. Core Operational Modules

### 5.1 School Intelligence
- Search schools by name, 11-digit UDISE code, district, and block.
- Detailed school infrastructure snapshots: student enrolment, faculty count, functional drinking water, boys and girls toilets, electricity, and boundary wall.
- Automated CSV import engine with validation and duplicate prevention.

### 5.2 Citizen Reporting & Reviewer Independence
- 5-step guided reporting form with citizen truth declaration.
- Automated tracking number generation (`SN-PAT-2026-XXXX`).
- Reviewer independence enforcement: volunteers and reporters are **strictly forbidden** from verifying their own submissions.

### 5.3 Authority Accountability & Bihar Sahyog Integration
- Authority directory for Patna: DEO, BEO, State Education Directorate, School Management Committees.
- Automatic formal representation generation with downloadable PDF.
- State grievance portal reference tracking (Bihar Sahyog docket numbers).
- Multi-tier lawful escalations: Reminders, Higher Authority, RTI requests, and Statutory Appeals.
- **Independent Ground Resolution Rule:** Issues are marked resolved only when verified independently through ground inspection.

### 5.4 Jan Sahayak Volunteer Programme
- Fixed unconditioned monthly stipend of **₹1,000** per active area volunteer.
- Stipends are strictly independent of complaint volume or outcomes.
- Structured screening, onboarding, task assignments, and field observation logs.

### 5.5 Financial Transparency & Limited Advance Funding
- Transparent funding formula: $\text{Target} = \text{Approved 2-Month Budget} - \text{Funds Allocated}$.
- Automatic campaign closure: Contributions auto-close the moment target is reached.
- Complete public ledger of income, approved expenses, and stipend disbursements.

---

## 6. Project Documentation Index

- [Architecture & Design](docs/ARCHITECTURE.md)
- [Database Schema & Dictionary](docs/DATABASE_SCHEMA.md)
- [Security, DPDP Act & Privacy](docs/SECURITY_AND_PRIVACY.md)
- [Deployment, Docker & Backup Guide](docs/DEPLOYMENT_AND_BACKUP.md)
- [Patna Pilot Operational Playbook](docs/PILOT_OPERATION_MANUAL.md)
- [Volunteer (Jan Sahayak) Manual](docs/VOLUNTEER_MANUAL.md)
- [Citizen User Guide](docs/CITIZEN_GUIDE.md)
