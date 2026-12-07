# Features

Priority: P1 named by the user, P2 core loop, P3 data model completeness, P4 collaboration, P5 admin and settings.

| ID | Area | Feature | Plan | Priority | Screens | Barriers | Status | Source |
|---|---|---|---|---|---|---|---|---|
| F-001 | Auth & Billing | Account signup, Stripe subscription billing, GDPR & 3-month deletion retention | Basic/Plus | P4 | S-001, S-002 | BR-001 | partial | [doc SRC-001], [doc SRC-002] |
| F-002 | Onboarding & Projects | Auto-provisioned `Demo Asthma Review` + quick project creation (title-only) | Basic | P2 | S-003 | BR-006 | partial | [doc SRC-003], [doc SRC-014] |
| F-003 | Search & Import | Direct fetch from PubMed (query), OpenAlex/ERIC (URL), RIS & `Save to Silvi` Chrome extension | Basic | P1 | S-004 | BR-002, BR-003 | partial | [doc SRC-004], [doc SRC-005] |
| F-004 | Deduplication | Automatic cross-database deduplication, duplicate count badge & `This is not a duplicate` unmerge | Basic | P1 | S-005 | BR-006 | partial | [doc SRC-006] |
| F-005 | Bulk Screening | Simultaneous multi-abstract `Bulk View` with keyword highlighting & `Decisions`/`Your Work` filters | Basic | P1 | S-005 | BR-006 | partial | [doc SRC-007], [doc SRC-014] |
| F-006 | AI Screening | Explicit project + per-criterion natural-language prompts (`>=1` include + `>=1` exclude seed) & bulk `Use AI decisions` | Plus | P1 | S-005, S-006 | BR-004, BR-005 | partial | [doc SRC-008], [doc SRC-014] |
| F-007 | Full-Text Retrieval | Auto open-access PDF/abstract fetch + university-library PDF capture via extension + DOI fallback | Basic | P2 | S-007 | BR-002, BR-003 | partial | [doc SRC-013], [doc SRC-014] |
| F-008 | Manual PDF Extraction | Single-pane study list + PDF viewer with highlight-to-tag (`Text`, `Numeric`, `Category`) & comments | Basic | P2 | S-007 | BR-006 | partial | [doc SRC-009], [doc SRC-014] |
| F-009 | AI PDF Extraction | `Let AI extract` with custom tag prompt optimization, clickable PDF paragraph jump & human `Approve` gate | Plus | P1 | S-007, S-008 | BR-004, BR-005 | partial | [doc SRC-009], [doc SRC-010] |
| F-010 | Blinding & Assignment | Configurable `Settings -> Blinding` (per user/artifact) & bulk `Assign to user` + conflict filter | Basic/Plus | P4 | S-005, S-011 | BR-001 | partial | [doc SRC-001], [doc SRC-011] |
| F-011 | Critical Appraisal | Dedicated Risk of Bias phase (`RoB2`, `AMSTAR2`, `NOS`) with signaling-question AI rationale & PDF highlights | Basic/Plus | P2 | S-009 | BR-004, BR-005 | partial | [doc SRC-012] |
| F-012 | Analysis & Plotting | In-app structured tables, sub-tables, interactive plots & CSV/Excel/reference export | Basic | P2 | S-010 | BR-006 | partial | [doc SRC-001], [doc SRC-009], [doc SRC-014] |
| F-013 | PRISMA Reporting | Automated PRISMA flow-chart tracking across screening & full-text stages | Basic | P2 | S-010 | BR-006 | partial | [doc SRC-001], [doc SRC-014] |
| F-014 | Evidence Library | Commercial `Evidence library` & `Research on track` living-review services | Enterprise | P5 | S-001 | BR-001 | partial | [doc SRC-001] |
