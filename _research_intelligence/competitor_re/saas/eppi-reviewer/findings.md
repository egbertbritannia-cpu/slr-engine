# Key Findings: EPPI-Reviewer

### B-001 Unmatched All-in-One Synthesis Breadth (Codesets + PDF Coding + R Stats + Gap Maps)
EPPI-Reviewer uniquely unifies screening, line-by-line qualitative PDF coding, active learning Priority Screening + Stopping Criteria, LLM evaluation, R meta-analysis, and `EPPI-Mapper` gap maps under one roof (`[doc SRC-003]`, `[doc SRC-011]`).

### B-002 Rigorous Radio-Button Code Invariants (`V6.18.1.0`)
The July 2026 release reveals subtle production constraints required when adding mutually exclusive radio-button codes to hierarchical coding trees: no `Admin` radio codes, no bulk-assign, no non-radio->radio upgrade, and no ancestor moves (`[doc SRC-004]`).

### B-003 Per-Review Sharing Tax & Read-Only Expiration Lockout
Pricing separates £10/mo solo seats from £35/mo shareable reviews (+20% UK VAT), reverting expired reviews to read-only (`[doc SRC-001]`), which academic evaluators cite as a cost penalty (`[doc SRC-009]`, `[doc SRC-010]`).

### B-004 Cloud SQL IO Bottlenecks Forced VM Rollback
EPPI-Centre's unusually candid postmortem documents how `Azure SQL Managed Instance` disk-IO caps crippled deduplication and backups, forcing a move back to SQL VMs (`[doc SRC-006]`) and later `V6.18.1.0` API rate limiting (`[doc SRC-004]`).

### B-005 Steep Onboarding & Legacy UX Reputation
Evaluators (`PMC6958795`, `PMC12947929`) highlight steep learning curves, video-dependent setup, and historical Silverlight ER4 friction (`[doc SRC-009]`, `[doc SRC-010]`).

### B-006 Directional User Pain Signals (`n = 14`, Small Sample)
Across 14 verbatim reviews (`feedback.md`, explicitly flagged `<30` small sample), top observed themes are dedup/import friction (3 reviews, 21%), pricing/cost (3, 21%, 2 sources), slow performance/lag (2, 14%, 2 sources), and complexity (`[doc SRC-009]`..`[doc SRC-012]`).
