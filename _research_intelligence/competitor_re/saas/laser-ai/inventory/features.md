# Features: Laser AI

Priority: P1 named in charter/core differentiator, P2 core loop, P3 data model completeness, P4 collaboration, P5 admin and settings.

| ID | Area | Feature | Plan | Priority | Screens | Barriers | Status | Source |
|---|---|---|---|---|---|---|---|---|
| F-001 | Auth & Org | Organization & Project two-tier RBAC (`Owner`/`Admin`/`Library`/`Data`/`Member` + 5 project roles) | All | P4 | S-001, S-003 | BR-005 | partial | [doc SRC-007], [doc SRC-023] |
| F-002 | Org Assets | Reusable organizational templates (instructions, highlight sets, DEFs, vocabularies) | All | P3 | S-003 | - | partial | [doc SRC-021], [doc SRC-022] |
| F-003 | Ingestion | RIS / TXT-RIS batch reference import with batch history & pre-distribution delete | All | P2 | S-005 | - | partial | [doc SRC-016] |
| F-004 | Deduplication | SuperDeduper 4-tier confidence clustering (`>=0.9`, `>=0.7`, `>=0.4`, `>=0.01`) & lowest-pair bucket rule | All | P1 | S-006 | - | partial | [doc SRC-001], [doc SRC-002] |
| F-005 | Deduplication | Side-by-side field diff (`✔`/`✖` + green/orange word highlights) & primary record priority rule | All | P2 | S-006 | - | partial | [doc SRC-002] |
| F-006 | Screening Setup | Screening Decision Logic Generator (narrative criteria -> promptless Yes/No/Unclear tree) | All | P1 | S-007 | BR-002 | partial | [doc SRC-003], [doc SRC-004] |
| F-007 | Screening Setup | Task distribution (Manual/Auto; Proportional, Individual slider, Open Pool) | All | P4 | S-007 | - | partial | [doc SRC-020] |
| F-008 | TiAb Screening | Modular AI screening (Decision Logic Executor hints/highlights, Record Prioritization, Abstract Formatting) | All | P1 | S-008 | BR-002 | partial | [doc SRC-003], [doc SRC-019] |
| F-009 | TiAb Screening | Focus Mode 3-pane workspace with hotkeys (`A`, `1-9`) & explicit `Send decision` batch commit | All | P2 | S-008 | - | partial | [doc SRC-019] |
| F-010 | Conflict Resolution | Automated & manual `IN vs OUT` / `OUT vs OUT` (exclusion hierarchy priority) conflict resolution | All | P4 | S-007 | - | partial | [doc SRC-017] |
| F-011 | PDF Management | External OpenAlex / Article Galaxy link-out & batch PDF upload with `AuthorName-Year-Title.pdf` auto-matching | All | P2 | S-009 | BR-003 | partial | [doc SRC-008], [doc SRC-025] |
| F-012 | PDF Management | AI-generated bibliographic references from unindexed PDFs with mandatory human approval | All | P3 | S-009 | BR-002 | partial | [doc SRC-012] |
| F-013 | Full-Text Screening | Full-text Decision Logic Executor with early-exclusion question ordering & PDF passage highlights | All | P1 | S-010 | BR-002, BR-006 | partial | [doc SRC-004] |
| F-014 | Extraction Setup | Relational DEF Creator (`Tabs -> Sections -> Subsections -> Fields`) with repeating arms/outcomes & versioning | All | P1 | S-011 | - | partial | [doc SRC-014], [doc SRC-015], [doc SRC-022] |
| F-015 | Extraction Setup | Hierarchical Controlled Vocabularies (`Parent -> Child -> Sibling`) with cross-project suggested terms | All | P3 | S-003, S-011 | - | partial | [doc SRC-021] |
| F-016 | Data Extraction | AI text extraction with cooperative outcome models & flashing PDF passage links | All | P1 | S-012 | BR-002, BR-006 | partial | [doc SRC-005], [doc SRC-014], [doc SRC-015] |
| F-017 | Data Extraction | AI table structure recognition & column/row-to-DEF mapping with mandatory batch human validation | All | P1 | S-012 | BR-002 | partial | [doc SRC-006], [doc SRC-012], [doc SRC-032] |
| F-018 | Quality Assurance | Dedicated QA validation stage & field-level *AI suggestion acceptance rate* calibration dashboard | All | P2 | S-012 | - | partial | [doc SRC-013], [doc SRC-014] |
| F-019 | Living Reviews | Incremental RIS batch ingestion with dedup protection for already-screened primaries & instruction/form versioning | All | P1 | S-005, S-006, S-011 | - | partial | [doc SRC-002], [doc SRC-014] |
| F-020 | Reporting | Auto-populated PRISMA Flow Diagram with manual DB/other source input & SVG/JPG export | All | P2 | S-013 | - | partial | [doc SRC-010] |
| F-021 | Results & Export | Flexible Extraction Analysis (group by Study/Arm/Country, freeze columns, type cast, CSV export) | All | P2 | S-013 | - | partial | [doc SRC-024] |
| F-022 | Results & Export | Simplified vs Statistical relational CSV extraction export | All | P3 | S-013 | - | partial | [doc SRC-018] |
| F-023 | Reporting | Rich-text Report Editor with reusable document templates, section locking, inline citations & Word/PDF export | All | P3 | S-014 | - | partial | [doc SRC-011], [doc SRC-014] |
| F-024 | Security & Legal | FedRAMP LI-SaaS, SOC 2, ISO 27001, GDPR DPA (SCCs), and zero-training PDF inference contract | Enterprise / All | P5 | S-003 | BR-001, BR-004, BR-006 | partial | [doc SRC-008], [doc SRC-009], [doc SRC-028] |
