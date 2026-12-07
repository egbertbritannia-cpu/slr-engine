# Feature Inventory: DistillerSR

| ID | Area | Feature | Priority | Tier / Gate | Source |
|---|---|---|---|---|---|
| F-001 | Import | Multi-database import, JSON import/export & bibliographic format profiles | must | Student+ / Departmental+ (JSON) | `[doc SRC-001]`, `[doc SRC-005]` |
| F-002 | Living Search | DistillerSR LitConnect auto-alerts (PubMed, OVID, EBSCO) | should | Research Project+ | `[doc SRC-001]` |
| F-003 | Dedup | Automated duplicate detection & Reference Allocation Filters | must | Student+ | `[doc SRC-001]`, `[doc SRC-010]` |
| F-004 | Screening | Configurable multi-Level screening with `users_to_process` & `skippable` | must | Student+ | `[doc SRC-003]`, `[doc SRC-005]` |
| F-005 | Screening | Smart PICO & Adverse Event (AE) term highlighting | should | Included in LevelSettings | `[doc SRC-005]`, `[doc SRC-015]` |
| F-006 | Conflicts & QC | Continuous QC, sampling QC (`enable_qc`), `agreement_level`, & disagreement routing | must | Student+ | `[doc SRC-003]`, `[doc SRC-005]` |
| F-007 | AI Screening | AI Re-Rank continuous prioritization (`enable_rerank`) | should | Student+ | `[doc SRC-001]`, `[doc SRC-005]` |
| F-008 | AI Screening | Smart Screening & AI exclusion double-check / DAISY autonomous mode | should | Student+ (double-check) / Enterprise (Smart) | `[doc SRC-001]`, `[doc SRC-003]`, `[doc SRC-005]` |
| F-009 | AI Screening | Custom AI Classifier Manager (build/train closed-ended labelers) | could | Institutional+ | `[doc SRC-001]`, `[doc SRC-003]` |
| F-010 | Full Text | Auto DOI/Unpaywall/PMC PDF fetch + RightFind & Article Galaxy purchasing | must | Student+ (DOI/Unpaywall) / Departmental+ (RightFind) | `[doc SRC-001]`, `[doc SRC-003]` |
| F-011 | Extraction | Hierarchical & repeatable extraction forms (`parent_form_id`, `is_repeatable`, `allow_clone`) | must | Student+ | `[doc SRC-003]`, `[doc SRC-005]` |
| F-012 | AI Extraction | Smart Evidence Extraction (SEE) from PDF tables & text with `ai_evidence` links | should | Enterprise / Add-on | `[doc SRC-003]`, `[doc SRC-004]`, `[doc SRC-005]` |
| F-013 | Quality | Standard & custom Risk of Bias templates (Cochrane RoB, validated dropdowns) | must | Student+ | `[doc SRC-003]` |
| F-014 | Reporting & Audit | Datarama query builder (`jmespath`), PRISMA diagram, & 21 CFR Part 11 audit trail | must | Student+ (Standard) / Enterprise (Part 11) | `[doc SRC-003]`, `[doc SRC-005]` |
| F-015 | Reuse & AI Chat | CuratorCR evidence reuse repository & Smart Chat / MCP LLM connector | could | Departmental+ Add-on / Enterprise | `[doc SRC-001]`, `[doc SRC-003]`, `[doc SRC-005]` |
| F-016 | API & Admin | OpenAPI v1.5.0 REST API, Cross-Project Tasks, Project Folders & SSO | could | Departmental+ / Institutional+ (API/SSO) | `[doc SRC-001]`, `[doc SRC-005]` |
