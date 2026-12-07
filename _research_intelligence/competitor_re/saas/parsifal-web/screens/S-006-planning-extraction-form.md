# S-006 Planning: Data Extraction Form
Features: F-005 · URL: `/:user/:slug/planning/extraction/ [inf] Q-002` · Status: draft

## Purpose
Build unlimited custom extraction fields across 7 validated types (`Boolean`, `String`, `Float`, `Integer`, `Date`, `Select One`, `Select Many`) (`[doc SRC-006]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-001]`, `[doc SRC-007]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-002`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Field list builder | Reorderable fields (`blog/11`), type selector, newline-stripping edit bug (`#123`) | C-003 | [doc SRC-006], [doc SRC-009] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New review before BibTeX import | Empty study list; Data Extraction form unavailable until QA checklist created | [doc SRC-006] |
| Typical | Active SLR workspace | 3-phase tabs (`Planning`, `Conducting`, `Reporting`) | [doc SRC-007] |
| Error | Login (`parsif.al/login/`) or duplicate `DataExtraction` export | `HTTP 500` or `Error: get() returned more than one DataExtraction` | [doc SRC-009] |

## Not tested
- Live authenticated DOM inspection (`Q-002`, blocked by L4 rule and Nov 2026 `HTTP 500` login outage `SRC-009`).
