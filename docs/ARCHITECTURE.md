# Shiksha Nigrani — Architecture & Technical Specifications

## 1. Architectural Philosophy
Shiksha Nigrani is built as an institutional, evidence-based civic accountability platform. The software architecture balances cost, security, extensibility, and maintainability.

### Key Principles:
1. **Modular Monolith:** Built with FastAPI and structured into domain modules (`auth`, `schools`, `reports`, `verification`, `authorities`, `representations`, `representatives`, `polls`, `volunteers`, `finance`, `analytics`, `governance`). Avoids distributed microservice operational overhead.
2. **Dual-Tier Storage Isolation:** Raw photos, videos, and uploaded files are stored strictly in private, access-restricted vaults. Public views display only human-reviewed, EXIF-scrubbed, and face-blurred derivatives.
3. **Backend-Enforced RBAC:** Frontend element hiding is never treated as security. Every API endpoint enforces role checks and domain permissions independently.
4. **Immutability of Accountability History:** Status transitions, representations, grievance references, and financial ledger entries are preserved in append-only audit histories.

---

## 2. Component Diagram

```
[ Client Layer (Responsive Web & Mobile) ]
                  |  (HTTPS / REST)
                  v
[ FastAPI API Router & RBAC Middleware ]
                  |
     +------------+------------+------------+
     |                         |            |
[ Auth & RBAC ]      [ School Intel ]  [ Citizen Reporting ]
     |                         |            |
[ Authority Liaison ] [ Volunteers ]   [ Finance & Advance Target ]
     |                         |            |
     +------------+------------+------------+
                  |
   +--------------+--------------+
   |                             |
[ PostgreSQL 16 + PostGIS ]  [ Dual-Tier Storage ]
                             - Private Evidence Vault
                             - Public Redacted Derivatives
```

---

## 3. Storage Architecture

```
storage/
├── private_evidence/        # AES-256 encrypted raw files (RESTRICTED)
│   ├── e4a19b...jpg        # Original upload with EXIF and raw metadata
└── public_derivatives/      # Redacted derivatives (PUBLIC)
    ├── redacted_e4a19b.jpg  # EXIF-stripped, face-blurred, watermarked
    └── Representation_*.pdf # Formal printable representation PDFs
```
