# Feature Inventory: Rayyan

| ID | Area | Feature | Priority | Tier / Gate | Source |
|---|---|---|---|---|---|
| F-001 | Import | Multi-format bibliographic upload via S3 presigned URL (RIS, BibTeX, EndNote, CSV) | must | Free+ | `[doc SRC-005]` |
| F-002 | Dedup | Duplicate detection & Systematic Auto-Resolver | must | Free (detect) / Essential+ (auto-resolve) | `[doc SRC-001]`, `[doc SRC-005]` |
| F-003 | Screening | Workbench with 15+ filtering facets & include/exclude keyword highlights | must | Free+ | `[doc SRC-001]`, `[doc SRC-005]`, `[doc SRC-009]` |
| F-004 | Screening | Programmable keyboard shortcuts & multi-select bulk actions | should | Essential+ | `[doc SRC-001]`, `[doc SRC-005]` |
| F-005 | Screening | Blind mode toggle & per-reviewer decision isolation | must | Free+ | `[doc SRC-005]` |
| F-006 | Conflicts | Majority-rule conflict resolution & arbitration queue | must | Advanced+ (majority rule) | `[doc SRC-001]` |
| F-007 | Sampling | Review subset sampling for pilot calibration & workload division | should | Free (1) / Advanced+ (unlimited) | `[doc SRC-001]`, `[doc SRC-005]` |
| F-008 | AI Screening | ML Relevance Ratings (1-5 stars) via `calculate_ratings` & embeddings | should | Free+ / Advanced+ (ratings+) | `[doc SRC-001]`, `[doc SRC-005]` |
| F-009 | AI Screening | ResearchPilot AI Reviewer & AI Analyzer (criteria-based Include/Exclude + reasoning) | should | Business/Academic+ | `[doc SRC-001]`, `[doc SRC-003]`, `[doc SRC-005]` |
| F-010 | AI Screening | ResearchPilot Chat with Your Data (0-1 relevance scored Q&A) | could | Business/Academic+ | `[doc SRC-003]` |
| F-011 | Full Text | Full-text PDF upload via My Library (`metadata_signature`) & viewer link | must | Free+ | `[doc SRC-005]` |
| F-012 | Extraction | Multi-stage promotion (`included`/`maybe`), custom extraction questions & JSON answer excerpts | must | Free+ / Advanced+ (AI PICO) | `[doc SRC-001]`, `[doc SRC-005]` |
| F-013 | AI Extraction | ResearchPilot Auto Extraction from PDFs with highlighted source text & human approval | should | Business/Academic+ | `[doc SRC-003]` |
| F-014 | Quality | Risk of Bias workspace (ROB2, ROBINS-I, QUADAS-2, NOS, JBI, AMSTAR 2, custom) | must | Advanced+ (NOS/MMAT) / Business+ (ROBINS-I) | `[doc SRC-001]`, `[doc SRC-004]` |
| F-015 | Export | Filtered export (`csv`, `ris`, `bib`, `enw`) & automated PRISMA flow diagram | must | Free+ (export) / Essential+ (PRISMA) | `[doc SRC-001]`, `[doc SRC-005]` |
| F-016 | API & Admin | OAuth2 REST API, Python SDK, Team management console & SSO/SAML | could | Business+ / Enterprise (API/SSO) | `[doc SRC-001]`, `[doc SRC-005]` |
