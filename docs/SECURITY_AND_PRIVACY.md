# Shiksha Nigrani — Security, Privacy & Safeguard Framework

## 1. Compliance with the Digital Personal Data Protection Act, 2023 (DPDP Act)

Shiksha Nigrani handles citizen observations and public accountability records with strict privacy engineering:

1. **Purpose Limitation & Data Minimisation:**
   - Registration requires only mobile number and password. Unnecessary sensitive personal data (Aadhaar, caste, religion, income) is never collected.
2. **Explicit Consent Logging:**
   - Every registration and reporting action logs a cryptographically verifiable `ConsentRecord` detailing terms version, timestamp, and IP hash.
3. **Right to Correction & Erasure:**
   - Citizens can request profile correction and lawful account deactivation via dedicated settings and administrative workflows.

---

## 2. Child Protection & Safeguarding Standards

Children in government schools are vulnerable individuals requiring maximum protection:

1. **Adult-Only Reporting:** The platform does not invite or solicit reports directly from minors.
2. **Mandatory Human Moderation:** Photos or videos uploaded by citizens are never automatically made public.
3. **Strict Ban on Child Imagery:** Reviewer checklists mandate verifying that uploaded derivatives contain **zero identifiable faces, uniforms, or personal details of children**. Any image containing identifiable children is blocked from public release.
4. **No Private Volunteer-Child Channels:** Volunteers are strictly prohibited from engaging in unsupervised, private communications with students.

---

## 3. Reporter Protection & Retaliation Prevention

1. **Sealed Identity:** The reporter's identity (full name, phone number, email) is permanently excluded from public serializers and frontend displays.
2. **Public Identifier:** Issues are identified exclusively through neutral sequential tracking numbers (e.g. `SN-PAT-2026-0001`).

---

## 4. Anti-Defamation & Neutrality Protocols

1. **Focus on Physical Conditions:** Reports focus on objective infrastructure conditions (e.g., non-functional taps, roof leaks), not personal character attacks.
2. **Right of Reply:** Official representations offer public authorities a formal 15–30 day window to provide responses, clarify context, or document planned remediation.
3. **No Fabricated Allegations:** Fictional demo data is strictly banned in production environments.
