# S-008 Conducting: Study Selection & Dedup
Features: F-008 · URL: `/:user/:slug/conducting/studies/ [inf] Q-002` · Status: draft

## Purpose
Find duplicates across sources, filter (`Unclassified`, `Accepted`, `Rejected`, `All`), inspect metadata (Year near title/abstract, clickable URL, DOI, BibTeX key), and accept/reject with criterion (`[doc SRC-007]`, `[doc SRC-010]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-001]`, `[doc SRC-007]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-002`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Filter & Duplicate bar | Status filter + `Find duplicates` across sources | C-005 | [doc SRC-007], [doc SRC-010] |
| 2 | Article list & detail card | Title, Year, Abstract, clickable URL, shared single-status Accept/Reject + criterion | C-005 | [doc SRC-007], [doc SRC-010] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New review before BibTeX import | Empty study list; Data Extraction form unavailable until QA checklist created | [doc SRC-006] |
| Typical | Active SLR workspace | 3-phase tabs (`Planning`, `Conducting`, `Reporting`) | [doc SRC-007] |
| Error | Login (`parsif.al/login/`) or duplicate `DataExtraction` export | `HTTP 500` or `Error: get() returned more than one DataExtraction` | [doc SRC-009] |

## Not tested
- Live authenticated DOM inspection (`Q-002`, blocked by L4 rule and Nov 2026 `HTTP 500` login outage `SRC-009`).
