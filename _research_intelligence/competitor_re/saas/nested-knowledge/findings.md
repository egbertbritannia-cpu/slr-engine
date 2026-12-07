# Findings

## Problems

| ID | Finding | Severity | Where | Evidence |
|---|---|---|---|---|
| B-001 | Switching between Dual Screening and Standard/Two-Pass screening discards all un-adjudicated individual reviewer decisions and reverts them to Unscreened. | high | Nest Settings / Dual Screening | [doc SRC-007] |
| B-002 | Smart MA Extraction is strictly capped at `<30` included studies and reads full-text tables only (ignoring narrative/text-reported numeric outcomes). | high | Smart MA Extraction | [doc SRC-005] |
| B-003 | Independent replication study (`doi.org/10.31222/osf.io/cyu3m_v1`) found 78.8% sensitivity, 58.6% annotation accuracy, very low RoB agreement (`kappa = 0.18`), and could not apply NK quantitative extraction due to system limitations. | high | AI Evaluation / RoB | [doc SRC-028] |
| B-004 | Smart Critical Appraisal internal validation shows modest-to-low expert IRR (`RoB2 = 0.60`, `JBI = 0.52`, `SIGN = 0.30`). | medium | Smart Critical Appraisal | [doc SRC-020] |
| B-005 | Steep commercial pricing (`$295/user/mo` Business Essentials; `$695/user/mo` Enterprise for AST/Robot Screener/Versioning), with collaboration completely disabled on the free first Nest. | high | Pricing & Access | [doc SRC-015], [doc SRC-025] |
| B-006 | Adaptive Smart Tags (AST) High Fidelity Mode takes 1-5+ minutes per study, and Smart Screener enforces hard limits (`5,000` abstracts, `1,000` full texts). | medium | Smart Screener / AST | [doc SRC-003], [doc SRC-004] |
| B-007 | Search Engine, Query, and Date Filter become immutable once an Automatic Search is added (only the recurring Schedule can be edited). | low | Literature Search | [doc SRC-009] |
| B-008 | Turning on Full-Text `Usage Rights` enforcement silently blocks AI tools on any journal whose ISSN is missing (`Unknown`) from the org rights table. | medium | Usage Rights | [doc SRC-023] |

## Strengths

- **True Living Review Engine**: Scheduled API searches (`PubMed`, `EuropePMC`, `ClinicalTrials.gov`, `DOAJ`, `MAUDE`, `OpenAlex`, org `Embase`) flow directly into `AutoLit` and live `Synthesis`, while `Nest Versions` lets teams pin `Synthesis` to a stable snapshot during ongoing updates [doc SRC-008], [doc SRC-009], [doc SRC-010].
- **Comprehensive Critical Appraisal + Stoplight Visuals**: Native support for 9+ appraisal systems (`SIGN`, `RoB v1/v2`, `JBI 2020`, `NOS`, `ROBINS-I`, `QUADAS-2`, `ROBIS`, `RoBIAS`, `RoBOAS`) at study or outcome scope [doc SRC-013].
- **Interactive Synthesis & Automated NMA**: Live Sunburst/Dendrogram qualitative explorer, Random/Fixed summary tables, Odds Ratio matrix, $I^2$, Forest Plots, SUCRA rankings, and PRISMA 2009/2020 up to 1200 DPI [doc SRC-012], [doc SRC-016], [doc SRC-017], [doc SRC-018].
- **RAISE & PALISADE AI Governance + Model Cards**: Publishes explicit model cards with precision/recall/AUC/IRR metrics (`SRC-002`, `SRC-020`) and stage-by-stage RAISE compliance guidance [doc SRC-021].
- **Publisher Usage Rights Compliance Matrix**: Per-search-engine and per-ISSN (via CCC RightFind or CSV) AI/ML permission enforcement [doc SRC-023].
