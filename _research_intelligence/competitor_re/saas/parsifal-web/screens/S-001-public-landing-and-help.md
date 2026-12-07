# S-001 Public Landing, About & Help
Features: F-001, F-013 · URL: `/, /about/, /help/, /blog/` · Status: draft

## Purpose
Public entry pages explaining Kitchenham & Charters SLR phases, 7 help tutorials, release blog, and tertiary-study pitch (`[doc SRC-001]`, `[doc SRC-002]`, `[doc SRC-003]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-001]`, `[doc SRC-007]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-002`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Top Bootstrap navbar | Brand `Parsifal`, `Blog`, `About`, `Help`, `Log in`, `Sign up` | C-001 | [doc SRC-001] |
| 2 | Hero & 3-pillar pitch | Distributed collaboration, extra protocol publishing, tertiary studies | — | [doc SRC-001] |
| 3 | Help article index | 7 Planning guides + `support@parsif.al` | — | [doc SRC-003] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New review before BibTeX import | Empty study list; Data Extraction form unavailable until QA checklist created | [doc SRC-006] |
| Typical | Active SLR workspace | 3-phase tabs (`Planning`, `Conducting`, `Reporting`) | [doc SRC-007] |
| Error | Login (`parsif.al/login/`) or duplicate `DataExtraction` export | `HTTP 500` or `Error: get() returned more than one DataExtraction` | [doc SRC-009] |

## Not tested
- Live authenticated DOM inspection (`Q-002`, blocked by L4 rule and Nov 2026 `HTTP 500` login outage `SRC-009`).
