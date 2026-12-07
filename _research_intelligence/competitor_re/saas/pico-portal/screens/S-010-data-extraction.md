# S-010 Data Extraction Config & Form
Features: F-009, F-010 · URL: `Settings > Data Extraction & Pending Data Extraction [inf] Q-001` · Status: draft

## Purpose
Mirrors `S-009` architecture with `Domains` (1 per record), repeating outcome `Sets`/`Tabs`, Excel template import, `Enable AI Query`, split PDF viewer, and green-check autosave (`[doc SRC-010]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-005]`–`[doc SRC-011]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-001`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Extraction builder & split view | `Domains`/`Sets`/`Tabs` builder + left PDF + right autosaving extraction questions | C-003, C-004 | [doc SRC-010] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New project before citation upload | Empty batch table; `Upload Articles` prompt | [doc SRC-008] |
| Typical | Active dual-review project | Dashboard counters + `ARCTIC` updates | [doc SRC-007] |
| Error | Incomplete required RoB/Extraction fields (`*`) | Warning dialog prompting checklist review + `Refresh` icon | [doc SRC-010] |
| Plan-gated | Free tier clicking `Ask AI` or `LibKey` | Restricted `Ask AI` access / licensed-user section | [doc SRC-002], [doc SRC-006] |

## Not tested
- Live authenticated `picoportal.net` DOM, ASP.NET XHR payloads, and `View Criteria` modal vs side-pane layout (`Q-001`, `Q-011`).
