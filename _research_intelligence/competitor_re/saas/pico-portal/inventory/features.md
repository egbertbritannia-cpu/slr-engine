# Features

Priority: P1 named by the user, P2 core loop, P3 data model completeness, P4 collaboration, P5 admin and settings.

| ID | Area | Feature | Plan | Priority | Screens | Barriers | Status | Source |
|---|---|---|---|---|---|---|---|---|
| F-001 | Auth & Billing | Account login (`picoportal.net`), free academic tier, Individual ($0/$29/$49) & annual org plans | All | P4 | S-001, S-002 | BR-001 | partial | [doc SRC-002], [doc SRC-003] |
| F-002 | Project & Workflows | Project setup (`Settings > Setup`) with 5 per-stage workflows (`Single`, `Single+QC`, `Dual`, `Dual+Principal`, `Calibration`) & `Criterion` | All | P2 | S-003, S-004 | BR-006 | partial | [doc SRC-005], [doc SRC-006] |
| F-003 | Collaboration & RBAC | 8-role hierarchy (`Owner`, `Co-Owner`, `Judicator`, `Principal Reviewer`, `Reviewer`, `Librarian`, `Assistant`, `Viewer`) & accuracy analytics | All | P4 | S-003, S-004 | BR-001 | partial | [doc SRC-007] |
| F-004 | Search & Import | 15+ bibliographic upload formats (PMID, RIS, BibTeX, EndNote, Ovid, WoS, Zotero, Excel) + Batch audit grid + Gray lit | All | P1 | S-005 | BR-006 | partial | [doc SRC-008] |
| F-005 | Deduplication | Confidence-tiered deduplication (`Merge Duplicates`, `Consider Duplicate for Different Publication`, `Make Primary`, `Not a duplicate`) | All | P1 | S-006 | BR-004 | partial | [doc SRC-006], [doc SRC-008], [doc SRC-014] |
| F-006 | Screening & ARCTIC | `ARCTIC` priority screening (`Likely Includes First`), PICO color keyword highlights, `Auto Advance`, batch sets (`40`/`60`/`100`), hotkeys (`Y`/`M`/`X`), custom exclude reasons | All | P1 | S-007 | BR-003, BR-004 | partial | [doc SRC-006], [doc SRC-009], [doc SRC-013] |
| F-007 | Full-Text & Triage | Embedded PDF viewer, `LibKey` institutional PDF resolver, `Supplemental Links/PDFs`, `Article Analysis` (RCT/language), `Full-Text Triage` study-type batching | Licensed/All | P2 | S-007, S-008 | BR-002 | partial | [doc SRC-006], [doc SRC-009] |
| F-008 | Risk of Bias | Configurable RoB workflow (`Single`/`QC`/`Dual`) + Excel templates + `Domains` & repeating `Sets`/`Tabs` + green-check autosave | Paid/Trial | P2 | S-009 | BR-003 | partial | [doc SRC-010], [doc SRC-015] |
| F-009 | Data Extraction | Custom/Excel extraction templates with 4 Question Types (`Single Select`, `Multi Select`, `Notes`, `Instructions`), `Domains`, repeating outcome `Sets`/`Tabs` | Paid/Trial | P1 | S-010 | BR-003 | partial | [doc SRC-010] |
| F-010 | Ask AI (LLM) | `Enable AI Query` prompt generation per RoB/Extraction question (executed via Support batch request) + Individual `Ask Your Data` | Paid/Support | P1 | S-009, S-010 | BR-005 | partial | [doc SRC-002], [doc SRC-010] |
| F-011 | PRISMA 2020 | `PRISMA 2020 (Beta)` PNG/JPEG/PDF export, `PRISMA2020` CSV export & `Study Selection AI` prose generator | All | P1 | S-011 | BR-006 | partial | [doc SRC-011] |
| F-012 | Snowball & Exports | Email-dispatched & `Export Dashboard` downloads: `Citations` (6 formats), `Keyword Frequency`, `Tagged Citations`, `Snowball Report` (Backward/Forward), `Team Analytics`, `AI Responses` | All | P2 | S-012 | BR-006 | partial | [doc SRC-011] |
| F-013 | Preferences & Blinding | `Remove Non-RCTs`, Judicator/Reviewer blinding toggles (`Show reviewer name`, `Show abstract eligibility`, `Show notes/tags`) | All | P4 | S-004 | BR-001 | partial | [doc SRC-006] |
| F-014 | Individual (ScholarIQ) | Natural-language-to-structured search, DOI enrichment, citation expansion, and conversational `Ask Your Data` | Individual | P3 | S-013 | BR-005 | partial | [doc SRC-002] |
| F-015 | Living Reviews | Central storage + incremental batch uploads + `ARCTIC` background updates for living reviews (COKA) | All | P5 | S-003, S-005 | BR-006 | partial | [doc SRC-001], [doc SRC-004], [doc SRC-007] |
