# Screen Inventory — Elicit

| ID | Screen | Route / Surface | Primary Role | Provenance |
| --- | --- | --- | --- | --- |
| S-001 | Home & Workflow Launcher | `/` | Entry launcher for Research Agent, Research Report, and Systematic Review | `[doc SRC-001]` `[doc SRC-004]` `[doc SRC-015]` |
| S-002 | Systematic Review Setup | `/reviews/{id}/setup` | Configure research question, PICO additional context, and stage settings | `[doc SRC-004]` `[inf] Q-002` |
| S-003 | Multi-Tab Paper Gather | `/reviews/{id}/gather` | Run parallel Question, Boolean, ClinicalTrials.gov, Library, and RIS/BibTeX searches | `[doc SRC-006]` `[inf] Q-002` |
| S-004 | Abstract Screening Workspace | `/reviews/{id}/screen-abstract` | Review AI abstract screening decisions, reasoning, and criteria | `[doc SRC-004]` `[inf] Q-002` |
| S-005 | Full-Text Screening Workspace | `/reviews/{id}/screen-fulltext` | Define full eligibility criteria and inspect quote-backed full-text rejections | `[doc SRC-005]` `[inf] Q-002` |
| S-006 | Data Extraction Matrix & Quote Drawer | `/reviews/{id}/extract` | Configure extraction columns, run extraction, and audit verbatim cell quotes | `[doc SRC-004]` `[doc SRC-008]` `[inf] Q-005` |
| S-007 | Research Report Viewer & Export | `/reports/{id}` | View cited synthesis report, source table (`135–200` refs), and export files | `[doc SRC-003]` `[doc SRC-014]` `[doc SRC-016]` |
| S-008 | Research Agent Session Canvas | `/agents/{id}` | Multi-turn research chat, live `ReducedAgentEvent` stream, file attach, Skills, artifacts | `[doc SRC-003]` `[doc SRC-015]` |
| S-009 | Paper Library & Collections | `/library` | Manage uploaded PDFs, Zotero sync, collections, tags, deduplication, 30-day trash | `[doc SRC-007]` `[doc SRC-022]` `[inf] Q-008` |
| S-010 | Projects Workspace | `/projects/{id}` | Shared context files, linked sessions, synthesized Project Summary, RBAC shares | `[doc SRC-003]` `[doc SRC-019]` `[inf] Q-007` |
| S-011 | Routines Scheduler | `/routines` | Configure daily/weekly recurring agent schedules, pause/resume/archive, inspect runs | `[doc SRC-003]` `[doc SRC-018]` |
| S-012 | Skills Manager | `/skills` | Browse, create, and attach reusable `SKILL.md` agent instruction bundles | `[doc SRC-017]` |
| S-013 | Browser Extension & EZProxy Settings | `/settings` + Chrome/Edge popup | Manage API keys (`elk_live_*`), EZProxy URL, Premium PDF parsing, and usage gauge | `[doc SRC-003]` `[doc SRC-012]` `[doc SRC-024]` |
| S-014 | Pricing, Usage & Quota Pause Banner | `/pricing` & in-app usage modal | Compare tiers, inspect monthly usage/weekly org cap, buy `$100` extra blocks, resume paused jobs | `[doc SRC-002]` `[doc SRC-003]` `[doc SRC-012]` |
