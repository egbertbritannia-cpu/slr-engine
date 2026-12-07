# Recon Map: CADIMA

## Core Loop
Stepwise, coordinator-gated evidence synthesis pipeline designed for non-medical and interdisciplinary teams: **Setup Review (PICO/PIT/PO) -> Modular Protocol -> Search Strings + RIS Upload -> Deduplicate -> Selection Criteria + Cohen's $\kappa$ Pilot -> Title / Abstract / Full-Text Screening -> Extract Studies from Papers -> Data Extraction (Online or `.xlsx` Offline) -> Critical Appraisal -> PRISMA `.docx` & `.xlsx` Export** (`[doc SRC-006]`, `[doc SRC-007]`).

## Stack & Architecture (Observed)
- **Framework**: PHP + Yii Framework v1.1 (`yiiframework.com`, `/assets/.../bootstrap-yii.css`, `/themes/grace/css/styles.css`) + Bootstrap + jQuery UI + Font Awesome 4.7 (`[doc SRC-001]`, `[doc SRC-006]`).
- **Infrastructure**: Apache 2.4 + Ubuntu Linux + MySQL (`[doc SRC-006]`) with daily 18:00 CET/CEST backups retained 6 months (`[doc SRC-002]`, `[doc SRC-006]`).
- **Hosting & Cost**: Permanently hosted free open-access service at Julius Kühn-Institut (JKI), Germany (`[doc SRC-003]`, `[doc SRC-006]`).

## Screen Inventory (`S-001`..`S-013`)
- `S-001` Public Landing & Evidence Synthesis Database (`1,768` public records)
- `S-002` Auth & Terms Gate Modals (`Login`, `Create new account`, `Forgotten password`, `Terms`)
- `S-003` Review Setup & Team Members (`RC` / `RM`, PICO/PIT/PO, SR vs Map)
- `S-004` Review Dashboard & Yii Step Menu
- `S-005` Protocol Builder & Compiler (`.docx`/`.xlsx`/`.pdf` blocks)
- `S-006` Literature Search & RIS `.txt` Upload (`select` checkbox + dedup trigger)
- `S-007` Merged Reference List & Duplicate Resolution
- `S-008` Selection Criteria & Cohen's $\kappa$ Consistency Check
- `S-009` Multi-Stage Screening (Title / Abstract / Full-Text + conflict view)
- `S-010` Select Studies From Papers (Article -> Study `1:N` split)
- `S-011` Data Extraction (Online Grid + `.xlsx` Offline Round-Trip)
- `S-012` Critical Appraisal (Validity rubric + co-displayed metadata)
- `S-013` Results Export & Public Publishing (PRISMA `.docx`, `.xlsx`, RIS)

## User Flows (`FL-001`..`FL-005`)
- `FL-001` Register, accept Terms, initialize review, invite team, compile protocol (~9 clicks happy path `[inf] Q-002`)
- `FL-002` Create search strings, upload RIS `.txt`, tick `select`, run dedup, reconcile merged list (~7 clicks `[doc SRC-002]`)
- `FL-003` Define criteria, run Cohen's $\kappa$ pilot, lock criteria, screen T/Ab/FT, resolve conflicts, extract studies (~10 clicks/batch `[doc SRC-006]`)
- `FL-004` Define appraisal & extraction columns, export `.xlsx`, fill offline, upload `.xlsx`, run critical appraisal (~8 clicks `[doc SRC-007]`)
- `FL-005` Generate PRISMA `.docx` + `.xlsx` + RIS exports and optionally publish to public registry (~4 clicks `[doc SRC-007]`)

## Reusable Components (`C-001`..`C-005`)
- `C-001` Global Header & Bootstrap Modals (`Login`, `Register`, `Terms`, `Support`, `Delete?`, `Error/Success`)
- `C-002` Yii Step-Wizard Left/Top Menu with Methodological Prompts
- `C-003` Criteria & Metadata Co-Display Screening/Appraisal Panel
- `C-004` Cohen's $\kappa$ Consistency Check Allocation & Score Widget
- `C-005` Excel (`.xlsx`) Offline Round-Trip Export/Upload Widget

## Inferred Data Model Summary
8 core entities (`E-001`..`E-008`): `User`, `EvidenceSynthesis`, `SearchStringBatch`, `ReferenceRecord`, `ScreeningRating`, `Study`, `ExtractionAndAppraisal`, `SynthesisExport`.

## Out-of-Scope / Uncloneable Moats
- JKI EU-funded institutional hosting & free public archive of `1,768` registered syntheses (`BR-006`) (`[doc SRC-004]`).
- Built-in literature search and statistical meta-analysis are absent from CADIMA itself (`[doc SRC-006]`).

## Size Estimate
**M (a few weeks)** — Straightforward multi-step CRUD workflow on relational tables, with the only non-trivial parts being `.xlsx` offline round-trip validation (`C-005`), Cohen's $\kappa$ sampling (`C-004`), and `1:N` article-to-study splitting (`E-006`).
