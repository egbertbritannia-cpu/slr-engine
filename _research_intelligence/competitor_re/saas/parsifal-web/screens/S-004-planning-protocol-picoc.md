# S-004 Planning: Protocol & PICOC
Features: F-002, F-003 · URL: `/:user/:slug/planning/protocol/ [inf] Q-002` · Status: draft

## Purpose
Structured protocol form: Objectives, reorderable Research Questions, PICOC facets, Keywords & Synonyms (`Related to` PICOC), Search String + `Suggested search string`, Sources, and IC/EC (`[doc SRC-004]`, `[doc SRC-007]`, `[doc SRC-009]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-001]`, `[doc SRC-007]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-002`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | PICOC & RQ sections | Reorderable RQs (`blog/11`), PICOC fields (`SRC-004`) | C-003 | [doc SRC-004], [doc SRC-007] |
| 2 | Keywords & Search String | Synonym mapper + `Suggested search string` button (`#132` overwrite bug) | C-003 | [doc SRC-008], [doc SRC-009] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New review before BibTeX import | Empty study list; Data Extraction form unavailable until QA checklist created | [doc SRC-006] |
| Typical | Active SLR workspace | 3-phase tabs (`Planning`, `Conducting`, `Reporting`) | [doc SRC-007] |
| Error | Login (`parsif.al/login/`) or duplicate `DataExtraction` export | `HTTP 500` or `Error: get() returned more than one DataExtraction` | [doc SRC-009] |

## Not tested
- Live authenticated DOM inspection (`Q-002`, blocked by L4 rule and Nov 2026 `HTTP 500` login outage `SRC-009`).
