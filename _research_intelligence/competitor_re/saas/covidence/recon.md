# Recon Map: Covidence

- **Scope & Mode**: Web SaaS (`app.covidence.org`), L4 observe-only from public Help Center (`SRC-003`..`SRC-017`), Pricing (`SRC-001`), Terms (`SRC-002`), and comparative papers (`SRC-018`, `SRC-019`, `SRC-020`).
- **Core Loop**: Create review & criteria (`S-001`) -> Import RIS/PubMed/EndNote & auto-dedup (`S-002`) -> Blind dual Title/Abstract screening with `Most relevant` active learning & highlights (`S-003`) -> Resolve conflicts (`S-005`) -> Full-text PDF upload/review with mandatory exclusion reasons (`S-004`) -> Merge references to Studies + side-by-side PDF Data Extraction & RoB + Consensus (`S-006`) -> Real-time PRISMA & RevMan/CSV/IRR export (`S-007`). `[doc SRC-003]` `[doc SRC-015]`
- **Screen Inventory (`S-001`..`S-007`)**: 7 core screens covering the linear Cochrane-aligned pipeline.
- **Flows (`FL-001`..`FL-004`)**:
  - `FL-001` Import & auto-dedup (~4 clicks; edge: missing abstracts, undo import, snowballed reference tagging).
  - `FL-002` Dual-blind screening & conflict resolution (~2 clicks/study; edge: `Maybe` conflict trigger, undo vote, RCT auto-exclude quarantine).
  - `FL-003` Full-text PDF upload & exclusion coding (~3 clicks/study; edge: protected/scanned PDF failures, OA auto-fetch gaps).
  - `FL-004` Extraction 2.0 / RoB consensus & PRISMA/RevMan export (~5 clicks/study; edge: Extraction 2 vs RevMan incompatibility, 1st-vs-2nd reviewer lock in Extraction 1).
- **Reusable Components (`C-001`..`C-004`)**: `C-001` Study Card & Highlighted Abstract, `C-002` Split-Pane PDF + Extraction Form, `C-003` Consensus Comparison Grid, `C-004` PRISMA Live Counter & Export Drawer.
- **Inferred Data Model (`E-001`..`E-007`)**: `Review`, `ImportBatch`, `Reference`, `Study` (studification parent), `ScreeningVote`, `ExclusionReason`, `ExtractionRecord` / `QualityAssessment`.
- **Out-of-Scope / Barriers (`BR-001`..`BR-004`)**: Institutional library sales channel & Cochrane partnership moat (`BR-001`), EPPI-Centre RCT classifier licensing (`BR-002`), publisher paywalled full-text access (`BR-003`), strict competitive-building ToS clause (`BR-004`).
- **Estimated Rebuild Size**: **L** (multi-stage relational studification + side-by-side PDF consensus engine).
