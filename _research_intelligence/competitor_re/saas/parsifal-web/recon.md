# Recon Map: Parsifal (Web Flow)

## Core Loop
Hosted Django web SaaS structured around Kitchenham & Charters (2007): **Planning (Objectives, PICOC, RQs, Keywords/Synonyms, Search String, Sources, IC/EC, QA Checklist, Typed Extraction Form) -> Conducting (BibTeX Import/Paste, Dedup, Study Selection, QA Scoring, Typed Data Extraction) -> Reporting (`.docx` & `.xlsx`/`.xls` Export)** (`[doc SRC-002]`, `[doc SRC-007]`).

## Hosted Stack & Status (Observed)
- **Version & Hosting**: `v2.2.1` (`© 2021 Simple Complex`, Vitor Freitas) at `https://parsif.al/` over HTTPS (`[doc SRC-001]`, `[doc SRC-007]`).
- **UI Stack**: Bootstrap 3 navbar (`Toggle navigation`), Django template views with `/static/CACHE/css/...` compressed assets (`[doc SRC-001]`, `[doc SRC-003]`).
- **Operational Reality (2023–2026)**: Hosted site shows dormancy concerns (`#120`) and recurring `HTTP 500` login failures (`#134`, `#137`, `#156`, `#163`–`#165`) (`[doc SRC-009]`).

## Screen Inventory (`S-001`..`S-012`)
- `S-001` Public Landing, About & Help
- `S-002` Login & Sign Up (`/login/`, `/signup/`)
- `S-003` Review Workspace & 3-Phase Tab Bar
- `S-004` Planning: Protocol & PICOC
- `S-005` Planning: Quality Assessment Checklist
- `S-006` Planning: Data Extraction Form (7 typed fields)
- `S-007` Conducting: Search (Scopus/ScienceDirect) & BibTeX Import/Paste
- `S-008` Conducting: Study Selection & Duplicates
- `S-009` Conducting: Quality Assessment Scoring
- `S-010` Conducting: Data Extraction
- `S-011` Reporting & Export (`.docx`, `.xlsx`/`.xls`)
- `S-012` Review Settings (`Manage Access`, `Transfer Ownership`) & Profile

## User Flows (`FL-001`..`FL-005`)
- `FL-001` Sign up, create review, fill PICOC & protocol (~8 clicks `[inf] Q-002`)
- `FL-002` Build weighted QA checklist + 7-type Data Extraction form (~7 clicks `[doc SRC-005]`, `[doc SRC-006]`)
- `FL-003` Import/paste BibTeX per source, find duplicates, screen studies (~6 clicks/batch `[doc SRC-007]`)
- `FL-004` Score Quality Assessment, extract structured data, mark Done (~5 clicks/study `[doc SRC-006]`, `[doc SRC-009]`)
- `FL-005` Export `.docx` report / Excel sheets & invite co-authors (`Manage Access`) (~4 clicks `[doc SRC-007]`)

## Reusable Components (`C-001`..`C-005`)
- `C-001` Top Bootstrap Navbar & User Dropdown
- `C-002` Three-Phase Review Sub-Navigation (`Planning`, `Conducting`, `Reporting`, `Settings`)
- `C-003` Reorderable Protocol / Checklist / Form Row Builder
- `C-004` BibTeX File Upload & Raw Text Paste Importer
- `C-005` Study Status & Selection Criterion Inline Card

## Size Estimate
**S–M (2–3 weeks clean-room)** — Classic form-driven CRUD without PDF annotation, active learning, or dual-reviewer blinding (`B-004`, `B-005`).
