# Key Findings: Rayyan

### B-001 Unified Polymorphic Customization Architecture
Nearly all article annotations (screening votes `1/0/-1`, `__EXR__` exclusion reasons, labels, and `__SYSTEM__STAGE__` JSON extraction answers) share `POST /customize` and `/bulk_customizations`, simplifying API surface at the cost of full-overwrite answer arrays (`[doc SRC-005]`).

### B-002 Non-Standard HTTP `SEARCH` Verb
Rayyan uses HTTP `SEARCH` with form-encoded `extra[...]` bracket payloads for workbench filtering (`[doc SRC-005]`), a crucial compatibility detail for API clients.

### B-003 Non-Idempotent `POST /blind` Race Condition
The SDK explicitly warns `blind()` flips state rather than setting it, making concurrent calls unsafe (`[doc SRC-005]`).

### B-004 Aggressive Freemium Paywalling of Core SLR Ergonomics
Essential workflows — PRISMA diagrams, Systematic Auto-Resolver, keyboard shortcuts, bulk triage (`Essential`), Majority Rule, NOS/MMAT (`Advanced`), and ResearchPilot AI (`Business $2,500/yr min`) — are tier-gated, driving Reddit frustration (`[doc SRC-001]`, `[doc SRC-012]`, `[doc SRC-013]`).

### B-005 Usability Friction on Default Keywords & Help
Academic testing (`PMC6958795`) found pre-filled Include/Exclude keywords intrusive and Help discoverability poor (`[doc SRC-009]`).

### B-006 User Demand Concentrated on Export, Dedup, Speed & Integrations
Across 85 verbatim reviews (`feedback.md`), top pain points are PRISMA/export (21 reviews, 25%), dedup/import (17, 20%), extraction rigidity (14, 16%), screening speed (14, 16%, 2 sources), blinding/kappa (12, 14%), and PDF handling (11, 13%).
