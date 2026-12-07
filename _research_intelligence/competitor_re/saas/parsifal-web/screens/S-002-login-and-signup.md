# S-002 Login & Sign Up
Features: F-001 · URL: `/login/, /signup/` · Status: draft

## Purpose
Username-or-email login (updated Sep 2021) and account registration (`[doc SRC-001]`, `[doc SRC-007]`). Subject to `HTTP 500` outages in 2024–2026 (`[doc SRC-009]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-001]`, `[doc SRC-007]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-002`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Top nav | Global header | C-001 | [doc SRC-001] |
| 2 | Auth card | Username/email + password inputs (`HTTP 500` regression `#163`–`#165`) | — | [doc SRC-007], [doc SRC-009] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New review before BibTeX import | Empty study list; Data Extraction form unavailable until QA checklist created | [doc SRC-006] |
| Typical | Active SLR workspace | 3-phase tabs (`Planning`, `Conducting`, `Reporting`) | [doc SRC-007] |
| Error | Login (`parsif.al/login/`) or duplicate `DataExtraction` export | `HTTP 500` or `Error: get() returned more than one DataExtraction` | [doc SRC-009] |

## Not tested
- Live authenticated DOM inspection (`Q-002`, blocked by L4 rule and Nov 2026 `HTTP 500` login outage `SRC-009`).
