# S-005 Planning: Quality Assessment Checklist
Features: F-004 · URL: `/:user/:slug/planning/quality/ [inf] Q-002` · Status: draft

## Purpose
Define reorderable QA questions, pre-defined weighted answers (e.g., `Yes=1.0`, `Partially=0.5`, `No=0.0`), and numeric `cutoff score` (`[doc SRC-005]`, `[doc SRC-007]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-001]`, `[doc SRC-007]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-002`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Questions & Answers builders | Reorderable rows + numeric weights + cutoff input | C-003 | [doc SRC-005], [doc SRC-007] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New review before BibTeX import | Empty study list; Data Extraction form unavailable until QA checklist created | [doc SRC-006] |
| Typical | Active SLR workspace | 3-phase tabs (`Planning`, `Conducting`, `Reporting`) | [doc SRC-007] |
| Error | Login (`parsif.al/login/`) or duplicate `DataExtraction` export | `HTTP 500` or `Error: get() returned more than one DataExtraction` | [doc SRC-009] |

## Not tested
- Live authenticated DOM inspection (`Q-002`, blocked by L4 rule and Nov 2026 `HTTP 500` login outage `SRC-009`).
