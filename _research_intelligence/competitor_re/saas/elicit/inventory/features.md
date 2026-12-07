# Feature Inventory — Elicit

| ID | Feature | Area | Tier / Availability | Provenance |
| --- | --- | --- | --- | --- |
| F-001 | Semantic + Keyword/Boolean Paper Search (`138M` corpus) | Search & Corpus | All plans (`maxResults` capped on API) | `[doc SRC-003]` `[doc SRC-021]` |
| F-002 | ClinicalTrials.gov Registry Search (`545k` trials) | Search & Corpus | All plans (`POST /search/trials`) | `[doc SRC-003]` `[doc SRC-021]` |
| F-003 | Multi-Tab Gather (`Question` / `Boolean` / `CT.gov` / `Library` / `RIS/BibTeX`) | Systematic Review | Pro / Scale / Enterprise | `[doc SRC-002]` `[doc SRC-006]` |
| F-004 | Retraction Status Search Filter (`exclude` / `include` / `only`) | Corpus Hygiene | Search API + Web filters | `[doc SRC-003]` |
| F-005 | Smart Library Deduplication (Elicit ID, DOI, title/semantic similarity) | Deduplication | All plans (`POST /library/sources`) | `[doc SRC-003]` `[doc SRC-007]` |
| F-006 | Guided 6-Stage Systematic Review Pipeline | Systematic Review | Pro / Scale / Enterprise | `[doc SRC-003]` `[doc SRC-004]` |
| F-007 | Abstract Screening with PICO/Context Criteria & Explanations | Screening | Pro / Scale / Enterprise | `[doc SRC-004]` `[doc SRC-006]` |
| F-008 | Optional Full-Text Screening with Quote-Backed Exclusions | Screening | Pro / Scale / Enterprise | `[doc SRC-005]` |
| F-009 | Structured AI Data Extraction Columns (`5` / `20` / `30` / `40` cols by tier) | Data Extraction | Plus+ (cols tiered) | `[doc SRC-002]` `[doc SRC-004]` |
| F-010 | Figure & Table Extraction | Data Extraction | Scale / Enterprise | `[doc SRC-002]` |
| F-011 | Verbatim Sentence-Level Quote & Source Links per Cell | Provenance | All plans | `[doc SRC-008]` `[doc SRC-030]` |
| F-012 | Automated Research Report (`135`–`200` sources, inline citations) | Synthesis | Plus+ (`POST /sessions/reports`) | `[doc SRC-002]` `[doc SRC-014]` |
| F-013 | Interactive Research Agent (`Library`-first + Web/Literature tools + Artifacts) | Agent & Synthesis | All plans (`POST /sessions/agents`) | `[doc SRC-003]` `[doc SRC-015]` |
| F-014 | Reusable Agent Skills (`SKILL.md` templates) | Agent & Automation | Pro / Scale / Enterprise | `[doc SRC-002]` `[doc SRC-017]` |
| F-015 | Scheduled Recurring Routines (Daily/Weekly IANA TZ) | Living Monitoring | Pro / Scale / Enterprise | `[doc SRC-002]` `[doc SRC-018]` |
| F-016 | Elicit Browser Extension + Local EZProxy Institutional PDF Fetch | Full-Text Retrieval | Pro+ SR workflows | `[doc SRC-024]` |
| F-017 | Persistent Library, Collections, Tags, Zotero Import & 30-Day Trash | Library Management | All plans | `[doc SRC-003]` `[doc SRC-022]` |
| F-018 | Premium PDF Parsing Toggle (heavier OCR/table parser) | PDF Parsing | Opt-in usage-billed | `[doc SRC-012]` `[doc SRC-022]` |
| F-019 | Shared Projects (`owner`/`writer`/`reader`), Context Files & Summaries | Collaboration | Pro / Scale / Enterprise | `[doc SRC-003]` `[doc SRC-019]` |
| F-020 | Dual Independent Screening / Live Team Collaboration | Collaboration | Scale (collab) / Enterprise (dual) | `[doc SRC-002]` |
| F-021 | Multi-Format Export (`CSV`, `XLSX`, `RIS`, `BIB`, `PDF`, `DOCX`, `TXT`) | Export | Plus+ (stage-scoped) | `[doc SRC-003]` `[doc SRC-016]` |
| F-022 | Public & Private Session Share Links (`GET/POST/PUT /shares`) | Sharing | All plans (`public` read-only) | `[doc SRC-003]` |
| F-023 | OpenAPI v2 REST API (`48` endpoints) + Hosted MCP Server (`OAuth 2.0`) | Developer Platform | Pro / Scale / Enterprise | `[doc SRC-003]` `[doc SRC-010]` `[doc SRC-011]` |
| F-024 | Unified Monthly Usage Pool + `pausedForInsufficientQuota` Resume | Billing & Resilience | All plans (`GET /usage`) | `[doc SRC-003]` `[doc SRC-012]` |
