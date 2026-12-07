# Features: Nested Knowledge

Priority: P1 named in charter/core differentiator, P2 core loop, P3 data model completeness, P4 collaboration, P5 admin and settings.

| ID | Area | Feature | Plan | Priority | Screens | Barriers | Status | Source |
|---|---|---|---|---|---|---|---|---|
| F-001 | Living Search | Scheduled Automatic API searches (`PubMed`, `EuropePMC`, `ClinicalTrials.gov`, `DOAJ`, `MAUDE`, `OpenAlex`) | All / Paid | P1 | S-005 | - | partial | [doc SRC-009], [doc SRC-027] |
| F-002 | Search & Query | `Smart Search` generator-critic Boolean query builder & PubMed/Embase MeSH query translation | Business+ | P2 | S-005 | BR-002 | partial | [doc SRC-009], [doc SRC-011], [doc SRC-025] |
| F-003 | Integrations | Organization-level Elsevier `Embase` API Key + Institutional Token integration & `Embase Sync` | Org | P3 | S-003, S-005 | BR-003 | partial | [doc SRC-010] |
| F-004 | Discovery | `Bibliomine` PDF reference mining (Cermine + PubMed/CrossRef) & parallel PRISMA Expert Recommendations lane | All | P2 | S-005, S-013 | - | partial | [doc SRC-001], [doc SRC-011], [doc SRC-012] |
| F-005 | Deduplication | Auto-deduplication (DOI/PMID/PMCID/title) + Duplicate Review queue (`Download Queue`, red diffs, `Fill Fields`) | All | P2 | S-006 | - | partial | [doc SRC-006] |
| F-006 | Screening Modes | 5 screening modes (`Standard`, `Dual`, `Two-Pass`, `Dual Two-Pass`, `Criteria-Based`) with blinded full-text upload status | Business+ | P1 | S-007, S-008 | - | partial | [doc SRC-007], [doc SRC-027] |
| F-007 | AI Screening | `RoboPICO` (GPL RobotReviewer NER) abstract PICO highlighting & Search Exploration term extraction | All | P2 | S-005, S-008 | - | partial | [doc SRC-001], [doc SRC-011] |
| F-008 | AI Screening | `Robot Screener` per-nest ML classifier (metadata + `ada-002` + Scite citations) replacing 2nd reviewer after >=50 decisions | Enterprise | P1 | S-007, S-008 | BR-002, BR-004 | partial | [doc SRC-002], [doc SRC-011], [doc SRC-025] |
| F-009 | AI Screening | `Smart Screener` zero-shot criterion Yes/No evaluator + `Thresholding` bulk apply & Dual 2nd-reviewer seat | Business+ | P1 | S-007, S-008 | BR-002 | partial | [doc SRC-003], [doc SRC-025] |
| F-010 | Inter-Rater QC | `Auto-Adjudicate` (`Any`/`Exact`/`Shared` exclusion parent) & live Cohen's kappa modal (`Activity -> Screening Agreement`) | Business+ | P2 | S-004, S-008 | - | partial | [doc SRC-007], [doc SRC-014] |
| F-011 | Extraction | Ontological hierarchical `Tag Hierarchy` (Standard, Form-based `Single Apply`/`Single Select`/`Multiple Select`, Interventions, Data Elements) | All | P1 | S-009, S-010 | - | partial | [doc SRC-027] |
| F-012 | AI Extraction | `Core Smart Tags` (PICO/Type/Location/Size on abstracts) & `Adaptive Smart Tags` (Enterprise OpenAI + `High Fidelity Mode` for tables/figures/diagrams) | Business+ / Enterprise | P1 | S-009, S-010 | BR-002, BR-006 | partial | [doc SRC-004], [doc SRC-024], [doc SRC-025] |
| F-013 | MA Extraction | Quantitative `MA Extraction` (Continuous/Dichotomous/Categorical, Single/Dual) & `Smart MA Extraction` (tables-only, <30 studies) | All / Enterprise | P1 | S-010 | BR-002 | partial | [doc SRC-005], [doc SRC-027] |
| F-014 | Critical Appraisal | 9 built-in appraisal checklists (`SIGN`, `RoB v1/v2`, `JBI 2020`, `NOS`, `ROBINS-I`, `QUADAS-2`, `ROBIS`, `RoBIAS`, `RoBOAS`) at Study or Outcome scope | All | P1 | S-011 | - | partial | [doc SRC-013], [doc SRC-027] |
| F-015 | AI Appraisal | `Smart Critical Appraisal (SCA)` full-text LLM checklist answers with source annotations (never overwrites human calls) | Enterprise | P2 | S-011 | BR-002 | partial | [doc SRC-020], [doc SRC-025] |
| F-016 | Study Inspector | `Study Inspector` layered/advanced Boolean filters, negation, inline `Study Modal`, Ref IDs & Bulk Actions (incl. Unpaywall PDF import) | All | P2 | S-012 | - | partial | [doc SRC-019], [doc SRC-027] |
| F-017 | Qualitative Synthesis | Interactive `Sunburst` & `Dendrogram` views (`Filter` vs `Zoom`, co-occurring tags, study drill-down, embeddable) | All | P2 | S-013 | - | partial | [doc SRC-016] |
| F-018 | Quantitative Synthesis | Live `Summary` (Random vs Fixed Effects, Table vs Visual), `Distribution` scatterplot & automated `Explore NMA` (OR matrix, $I^2$, Forest Plot, SUCRA) | All | P1 | S-013 | - | partial | [doc SRC-017], [doc SRC-018] |
| F-019 | PRISMA & Sharing | Live `PRISMA` 2009/2020 toggle, date-range cutoff, Study vs Report counts, 1200 DPI PNG/TIFF/JPEG & QR/link sharing | All | P2 | S-013 | - | partial | [doc SRC-012] |
| F-020 | Living Versioning | `Nest Versions` manual point-in-time snapshots, pinning `Synthesis` to an earlier version, and `Restore Copy` | Enterprise | P1 | S-014 | - | partial | [doc SRC-008], [doc SRC-025] |
| F-021 | Reporting | `Manuscript Editor`, `Abstract Editor`, `Smart Abstract`, `Smart Insights`, `Custom Table Export`, RIS/PDF/CSV exports | All / Enterprise | P3 | S-014 | - | partial | [doc SRC-001], [doc SRC-027] |
| F-022 | Collaboration | Org-owned nests, `AutoLit` vs `Synthesis` split access, cross-org collaboration, user-agnostic seats, white labeling | Business+ / Enterprise | P4 | S-003, S-014 | BR-005 | partial | [doc SRC-015], [doc SRC-025] |
| F-023 | Copyright Compliance | Organization `Usage Rights` matrix (Abstract AI/ML per engine; Full-Text Print/Digital/AI-ML/Reactive Share per ISSN via CCC RightFind or CSV) | Org | P1 | S-003 | BR-003, BR-006 | partial | [doc SRC-023] |
| F-024 | AI Governance | Public AI Model Cards (`Robot Screener`, `SCA`), RAISE compliance guide & PALISADE transparency | All | P5 | S-004 | BR-001, BR-007 | partial | [doc SRC-002], [doc SRC-011], [doc SRC-020], [doc SRC-021] |
