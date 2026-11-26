# Shiksha Nigrani — Database Schema & Data Dictionary

## 1. Relational Design Overview
The database uses PostgreSQL 16 (with PostGIS for spatial geometries). Primary keys are standard UUIDv4 strings to avoid sequential predictability.

---

## 2. Core Tables by Domain

### 2.1 Identity & Access
- `users`: Core account (phone, email, hashed_password, is_active, is_verified).
- `roles`: 11 system roles (`public_visitor`, `registered_citizen`, `active_volunteer`, etc.).
- `user_roles`: Many-to-many role assignments with audit timestamps.
- `sessions`: Active tokens with SHA-256 token hashing and revocation tracking.
- `consent_records`: Explicit consent audit records complying with DPDP Act, 2023.

### 2.2 Geography & Schools
- `states`, `districts`, `blocks`, `panchayats`: Administrative hierarchy in Bihar.
- `schools`: UDISE code (11-digit unique index), school name, category, management type, coordinates.
- `school_facilities`: Infrastructure snapshot (enrolment, drinking water functional, toilets, electricity, library, playground).
- `data_import_jobs`: CSV ETL job records, duplicate counts, error logs.

### 2.3 Citizen Reporting & Verification
- `issue_categories`: 12 official categories (Drinking water, Toilets, Building, Electricity, etc.).
- `issues`: Tracking number (`SN-PAT-2026-XXXX`), school link, encrypted reporter link, 15-state lifecycle status.
- `issue_evidence`: Private storage path, public redacted path, checksum SHA-256, EXIF stripped flag.
- `issue_status_history`: Append-only transition audit log with user responsible and formal reasons.
- `verification_reviews`: Outcome, notes, conflict-of-interest declaration.
- `verification_checklists`: Structured 8-point physical check.

### 2.4 Authority Accountability
- `authority_offices`: DEO, BEO, SMC, State Directorate.
- `authority_designations`: Specific designations linked to offices.
- `authority_submissions`: Official representations, target response date, generated PDF path.
- `authority_responses`: Formal responses received from departments.
- `grievance_references`: Bihar Sahyog and portal tracking docket numbers.
- `escalations`: Reminders, Higher Authority, RTI requests, Statutory Appeals.

### 2.5 Representatives, Polls, Volunteers & Finance
- `representatives`, `commitments`, `legislative_activities`: Public promises and parliamentary work.
- `polls`, `poll_options`, `poll_votes`: Secret ballot hash voting preventing duplicate votes.
- `volunteer_applications`, `volunteer_profiles`, `volunteer_stipends`: Recruitment and ₹1,000 monthly stipend register.
- `budgets`, `budget_lines`, `funding_campaigns`, `donations`, `expenses`: Formula-enforced advance funding.
