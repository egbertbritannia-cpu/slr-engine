# Key Findings: DistillerSR

### B-001 Declarative Level + Hierarchical Repeatable Form Architecture
Public OpenAPI v1.5.0 (`34` paths, `28` schemas) shows DistillerSR models workflows as configurable `LevelSettings` (quorum, QC, AI Re-Rank, highlights) paired with nested repeatable `LevelFormSettings` (`parent_form_id`, `is_repeatable`, `allow_clone`) (`[doc SRC-005]`).

### B-002 Autonomous DAISY Flags Coexist with 21 CFR Part 11 Auditability
`LevelFormSettings` exposes `daisy_submit_response`, `daisy_exclude_old_levels`, and `fully_automated_form_reference`, letting regulated teams configure autonomous or independent-AI-validated screening alongside full `submitted_at` / versioned audit trails (`[doc SRC-003]`, `[doc SRC-005]`).

### B-003 Datarama Acts as Universal Query, JMESPath & Write-Back Engine
Rather than fixed CSV exports, `DataramaRequest` supports 57 query/display/export switches including `jmespath`, `consensus_filter`, `show_previous_versions`, `aggregate_projects`, `cur_export_options`, and `export_to_l1` (`[doc SRC-005]`).

### B-004 Heavy Enterprise Paywalls & No Free Trial
Even basic academic automation (LitConnect `$194/mo`), JSON I/O (`Departmental`), and API/SSO/AI Classifiers (`Institutional`) require multi-tier upgrades, and no free trial exists (`[doc SRC-001]`, `[doc SRC-008]`).

### B-005 Steep Learning Curve & Reference Allocation Confusion
Reddit (`1r2h3m9`) and academic papers (`PMC12947929`) report confusing discrepancies between uploaded vs reviewable reference counts and slow onboarding (`[doc SRC-009]`, `[doc SRC-010]`, `[doc SRC-013]`).

### B-006 Top User Friction Areas in `feedback.md`
Across 35 verbatim reviews (`feedback.md`), primary pain themes are PRISMA/audit/export (6 reviews, 17%), dedup/import friction (4, 11%), extraction setup rigidity/time (3, 9%), manuscript privacy (2, 6%), screening UX (2, 6%), PDF handling (2, 6%), and pricing/support (2 each, 6%).
