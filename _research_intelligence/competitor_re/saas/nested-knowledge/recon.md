# Recon Map: Nested Knowledge

- **Product**: Nested Knowledge (`AutoLit` + `Synthesis`, by Nested Knowledge, Inc.) [doc SRC-026]
- **Platform**: Web SPA (`nested-knowledge.com`, React/Vite shell; docs at `about.nested-knowledge.com/docs/`) [doc SRC-001], [inf] Q-006
- **Size**: **XL** (14+ screens, 6 core workflows, 12 entities, 7 scheduled search APIs + Embase, 5 screening modes, ontological Tag Hierarchy, 9+ Critical Appraisal tools, live NMA/Sunburst Synthesis, ISSN Usage Rights) [doc SRC-023], [doc SRC-027]

## Core Loop
```
Create Nest & Configure Settings (Protocol, Screening Mode, Appraisal Systems, Usage Rights)
  -> Literature Search (Scheduled APIs: PubMed/EuropePMC/CT.gov/DOAJ/MAUDE/OpenAlex/Embase; RIS/CSV; Bibliomine)
  -> Auto-Deduplication & Duplicate Review (Download Queue -> Override/Merge/Clear)
  -> Screening (Standard / Dual / Two-Pass / Robot Screener / Smart Screener + RoboPICO -> Adjudicate + Live Kappa)
  -> Qualitative Tagging (Hierarchical Tag Tree + Core/Adaptive Smart Tags + High Fidelity Table/Figure Mode)
  -> Meta-Analytical Extraction (Continuous/Dichotomous/Categorical Data Elements + Smart MA Extraction <30 studies)
  -> Critical Appraisal (RoB 2/ROBINS-I/JBI/SIGN/QUADAS-2/NOS + Smart Critical Appraisal)
  -> Live Synthesis & Nest Versions (PRISMA 2009/2020, Sunburst/Dendrogram, NMA/Forest/SUCRA, Manuscript, Pinned Versions)
```
[doc SRC-001], [doc SRC-005], [doc SRC-006], [doc SRC-007], [doc SRC-008], [doc SRC-009], [doc SRC-012], [doc SRC-013], [doc SRC-016], [doc SRC-018]

## Screen Inventory Summary (`S-001`..`S-014`)
- `S-001` Auth & Account Portal
- `S-002` Nests Homepage & Organization Folders
- `S-003` Organization Management, Integrations (Embase/RightFind) & Usage Rights
- `S-004` Nest Home, Protocol & Activity (Live Cohen's Kappa)
- `S-005` Literature Search & Scheduled Automatic Searches
- `S-006` Duplicate Review Queue & Diff Modal
- `S-007` Screening Configuration (Modes, Criteria, Smart Config, Smart Screener, Thresholding)
- `S-008` Screening Workspace & Adjudication Queue (RoboPICO + Dual Blinding)
- `S-009` Tag Hierarchy Configurator & Smart Tags (Core / Adaptive / High Fidelity)
- `S-010` Qualitative Tagging & Meta-Analytical Extraction Workspace
- `S-011` Critical Appraisal & Smart Critical Appraisal (SCA)
- `S-012` Study Inspector (Layered/Advanced Filters & Bulk Actions)
- `S-013` Synthesis Hub (PRISMA, Qualitative Sunburst/Dendrogram, Quantitative Summary & NMA)
- `S-014` Nest Settings, Nest Versions & Manuscript/Export Studio

## Flow Inventory Summary (`FL-001`..`FL-006`)
- `FL-001` Living Literature Search, Bibliomine & Duplicate Review (~6 clicks) [doc SRC-006], [doc SRC-009], [doc SRC-011]
- `FL-002` Blind Dual / Robot / Smart Screening & Adjudication (~5 clicks setup + 1 click/record + Auto-Adjudicate) [doc SRC-002], [doc SRC-003], [doc SRC-007]
- `FL-003` Ontological Tagging & Adaptive Smart Tags (`Recommend` vs `Apply`) (~6 clicks) [doc SRC-004], [doc SRC-024]
- `FL-004` Meta-Analytical Extraction & Automated Network Meta-Analysis (~7 clicks) [doc SRC-005], [doc SRC-017], [doc SRC-018]
- `FL-005` Critical Appraisal (Study/Outcome Scope) & SCA Verification (~5 clicks) [doc SRC-013], [doc SRC-020]
- `FL-006` Living Review Nest Version Pinning & PRISMA/Synthesis Sharing (~4 clicks) [doc SRC-008], [doc SRC-012], [doc SRC-016]

## Reusable Components (`C-001`..`C-008`)
- `C-001` Nest Left Sidebar & Background Job Indicator (3-bars icon)
- `C-002` Research Question Refinement & Smart Config Modal
- `C-003` Study Modal (Abstract, Full Text, Supplements, Tags, MA Data, Comments)
- `C-004` Ontological Tag & Data Element Tree Builder
- `C-005` RoboPICO Highlighted Abstract & Annotation Viewer
- `C-006` Boolean Tag & Workflow Filter Builder (Study Inspector / Synthesis)
- `C-007` Interactive Synthesis Visualization Canvas (Sunburst, Dendrogram, NMA, Stoplight)
- `C-008` PRISMA 2009/2020 & Share/QR Export Bar

## Inferred Data Model Summary (`E-001`..`E-012`)
`E-001` Organization & Integrations, `E-002` Org/Nest Member & Role, `E-003` Nest & Settings, `E-004` Nest Version Snapshot, `E-005` Literature Search & Schedule, `E-006` Study Record & Deduplication Queue Item, `E-007` Screening Decision & Adjudication, `E-008` Tag Node & Tag Application, `E-009` Intervention / Data Element & MA Value, `E-010` Critical Appraisal Assessment, `E-011` Usage Rights Rule (Engine / ISSN), `E-012` Manuscript & Custom Export.

## Out-of-Scope Moats
- Elsevier Embase API institutional partnership & CCC RightFind rights registry integration [doc SRC-010], [doc SRC-023]
- Scite supporting/contrasting citation index integration inside Robot Screener [doc SRC-002], [doc SRC-011]
- Full cloud multi-org collaboration & white-label Synthesis hosting [doc SRC-015], [doc SRC-025]
