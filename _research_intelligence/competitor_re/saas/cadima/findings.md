# Findings

## Problems

| ID | Finding | Severity | Where | Evidence |
|---|---|---|---|---|
| B-001 | Daily 18:00 CET/CEST database backup degrades performance for ~15 minutes globally. | medium | Global (`S-001`..`S-013`) | [doc SRC-002] |
| B-002 | RIS `.txt` is the only supported reference import format; BibTeX/CSV/EndNote XML require external conversion first. | high | Search upload (`S-006`) | [doc SRC-002], [doc SRC-006] |
| B-003 | Linear team rigidity: same reviewer set must participate across Title, Abstract, and Full-Text stages (`SRC-006`). | high | Study selection (`S-009`) | [doc SRC-006] |
| B-004 | No custom screening labels/tags beyond binary Include/Exclude + exclusion reasons; scored <75% in Harrison 2020. | medium | Screening (`S-009`) | [doc SRC-008] |
| B-005 | Zero AI/active-learning prioritization in production screening (RapidMiner prototype from 2018 never reached general release). | high | Screening (`S-009`) | [doc SRC-006], [doc SRC-010] |
| B-006 | Built-in literature search and statistical quantitative synthesis (meta-analysis) are omitted; users must export to R/external tools. | medium | Search & Synthesis (`S-006`, `S-013`) | [doc SRC-006] |
| B-007 | Editing selection criteria mid-review invalidates consistency checks and risks losing prior ratings (`SRC-006`). | high | Selection criteria (`S-008`) | [doc SRC-006] |
| B-008 | Confusing implicit checklist gates: forgetting to tick `select` on search strings or run `Select studies from papers` leaves downstream lists empty. | medium | Search & Extraction (`S-006`, `S-010`) | [doc SRC-002] |

## Strengths
- Completely free of charge with unlimited team members and multi-disciplinary support (PICO, PIT, PO; Systematic Reviews & Systematic Maps) (`[doc SRC-001]`, `[doc SRC-007]`).
- Explicit **Article vs. Study (`1:N`) separation** (`Select studies from papers`) prevents conflating multiple trials reported in one paper (`[doc SRC-002]`, `[doc SRC-006]`).
- **Offline Excel (`.xlsx`) data extraction round-trip** lets teams extract offline and re-upload without losing audit linkage (`[doc SRC-006]`, `[doc SRC-007]`).
- Pre-screening **Cohen's kappa ($\kappa$) pilot consistency check** enforces criteria calibration before full screening (`[doc SRC-006]`, `[doc SRC-007]`).
- Well-implemented full-text PDF screening co-display (praised alongside Covidence in Harrison 2020) and automatic PRISMA `.docx` flow diagram generation (`[doc SRC-007]`, `[doc SRC-008]`).
