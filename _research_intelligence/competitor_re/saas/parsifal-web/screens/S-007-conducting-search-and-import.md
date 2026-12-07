# S-007 Conducting: Search & Import Studies
Features: F-006, F-007 · URL: `/:user/:slug/conducting/import/ [inf] Q-002` · Status: draft

## Purpose
Execute Elsevier Scopus/ScienceDirect search previews (broken `#54`, `#149`) or import BibTeX via file upload or raw text paste grouped per Source (`[doc SRC-007]`, `[doc SRC-009]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-001]`, `[doc SRC-007]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-002`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Source import tabs | Per-source BibTeX file upload & raw BibTeX paste | C-004 | [doc SRC-007] |
| 2 | Database search preview | Scopus / ScienceDirect query runner | C-004 | [doc SRC-007], [doc SRC-010] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New review before BibTeX import | Empty study list; Data Extraction form unavailable until QA checklist created | [doc SRC-006] |
| Typical | Active SLR workspace | 3-phase tabs (`Planning`, `Conducting`, `Reporting`) | [doc SRC-007] |
| Error | Login (`parsif.al/login/`) or duplicate `DataExtraction` export | `HTTP 500` or `Error: get() returned more than one DataExtraction` | [doc SRC-009] |

## Not tested
- Live authenticated DOM inspection (`Q-002`, blocked by L4 rule and Nov 2026 `HTTP 500` login outage `SRC-009`).
