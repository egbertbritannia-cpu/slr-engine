# Recon Map: Laser AI

- **Product**: Laser AI (by Evidence Prime Inc. / Evidence Prime sp. z o.o.) [doc SRC-027], [doc SRC-028]
- **Platform**: Web SaaS (`app.laser.ai`), desktop-first workflow [doc SRC-026], [doc SRC-027]
- **Size**: **XL** (14+ screens, 6 core workflows, 12 core entities, 2-tier Org+Project RBAC, multi-model AI pipeline, relational DEF, FedRAMP LI-SaaS / SOC 2 / ISO 27001 compliance) [doc SRC-007], [doc SRC-008], [doc SRC-015]

## Core Loop
```
Create Project & Reuse Org Assets (Instructions, DEF, Controlled Vocabularies, Highlight Sets)
  -> Import RIS Batches (with Living Review incremental batches)
  -> SuperDeduper 4-Tier Confidence Clustering (Auto-confirm Very High/High/Medium; Manual Low/Mixed)
  -> Distribute Tasks (Manual/Auto; Proportional/Individual/Open Pool)
  -> TiAb Screening (Focus Mode + Active Learning Prioritization + Decision Logic Hints -> Send Decision -> Conflict Resolution)
  -> Full-Text PDF Retrieval (OpenAlex / Article Galaxy external fetch -> Batch Upload & Auto-Match)
  -> Full-Text Screening (PDF Viewer + Decision Logic Executor -> Conflict Resolution)
  -> Relational Data Extraction (Tabs/Sections/Subsections + AI Text/Table Suggestions + Highlight Linking + QA Stage)
  -> Results (PRISMA SVG/JPG, Flexible Extraction Analysis Pivot/CSV, Report Editor DOCX/PDF)
```
[doc SRC-001], [doc SRC-002], [doc SRC-003], [doc SRC-004], [doc SRC-006], [doc SRC-008], [doc SRC-010], [doc SRC-011], [doc SRC-015], [doc SRC-024]

## Screen Inventory Summary (`S-001`..`S-014`)
- `S-001` Sign-In & Auth Portal
- `S-002` My Projects List & Workspace Shell
- `S-003` Organization Settings & Reusable Assets Hub (Templates, Vocabularies, Highlight Sets, Team)
- `S-004` Single Project Dashboard (Progress Cards, Dual Notifications, Stage Nav)
- `S-005` Reference List & RIS Import Manager
- `S-006` SuperDeduper Confidence Batches & Focus Comparison Mode
- `S-007` TiAb Stage Dashboard (Instructions, Task Distribution, Conflicts, Statistics)
- `S-008` TiAb Screening Focus Mode (3-Pane Active-Learning Workspace)
- `S-009` PDF Management & Auto-Matching Hub
- `S-010` Full-Text Screening Dashboard & Focus Mode
- `S-011` Data Extraction Form (DEF) Creator & Versioning
- `S-012` Data Extraction Workspace & QA Review (PDF Highlights + Table Extractor + Acceptance Telemetry)
- `S-013` Results: PRISMA Flow Diagram & Flexible Extraction Analysis
- `S-014` Results: Report Editor & DOCX/PDF Export

## Flow Inventory Summary (`FL-001`..`FL-006`)
- `FL-001` Project Setup & RIS Batch Import (~6 clicks) [doc SRC-016], [doc SRC-026]
- `FL-002` SuperDeduper Confidence-Banded Deduplication (~5 clicks/batch) [doc SRC-001], [doc SRC-002]
- `FL-003` AI-Assisted TiAb Screening & Conflict Adjudication (~4 clicks setup + 1 hotkey/record + 2 clicks `Send decision`) [doc SRC-003], [doc SRC-017], [doc SRC-019]
- `FL-004` External Full-Text PDF Retrieval, Batch Matching & Full-Text Screening (~7 clicks) [doc SRC-004], [doc SRC-008], [doc SRC-025]
- `FL-005` Relational DEF Configuration, AI Text/Table Extraction & QA (~8 clicks setup + 1 click/suggestion) [doc SRC-005], [doc SRC-006], [doc SRC-015]
- `FL-006` Living Review Batch Append, Flexible Analysis Pivot & Report Export (~6 clicks) [doc SRC-002], [doc SRC-011], [doc SRC-024]

## Reusable Components (`C-001`..`C-008`)
- `C-001` Left Project & Stage Navigation Rail
- `C-002` Bibliographic Reference Table & Boolean Filter Drawer
- `C-003` Three-Pane Focus Mode Shell
- `C-004` AI Decision Logic Tree & Rationale Card
- `C-005` Side-by-Side PDF Viewer with Flashing Passage Highlights
- `C-006` Hierarchical Controlled Vocabulary Picker
- `C-007` Task Distribution & Workload Slider Modal
- `C-008` Relational DEF Subsection Repeater & Table Mapper

## Inferred Data Model Summary (`E-001`..`E-012`)
Core relational entities: `E-001` Organization, `E-002` User & Role Assignment, `E-003` Project, `E-004` Reference Batch & Reference Record, `E-005` Duplicate Cluster, `E-006` Screening Instruction & Decision Logic, `E-007` Screening Task & Decision, `E-008` Full-Text PDF Attachment, `E-009` Data Extraction Form (DEF) & Version, `E-010` Controlled Vocabulary & Term, `E-011` Extracted Entry & Linked Evidence Span, `E-012` Report & Section Lock.

## Out-of-Scope Moats
- Proprietary fine-tuned extraction & table recognition models (`Dextr`-lineage / clinical & animal domain models) [doc SRC-005], [doc SRC-006]
- FedRAMP LI-SaaS, SOC 2, ISO 27001 institutional compliance certifications [doc SRC-008]
- Article Galaxy commercial document-delivery integration [doc SRC-008]
- Evidence Prime GRADEpro institutional customer network [doc SRC-027], [doc SRC-029]
