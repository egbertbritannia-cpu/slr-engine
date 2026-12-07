# S-004 Project Setup, Preferences & Criterion
Features: F-002, F-013 · URL: `Settings > Setup / Preferences / Criterion [inf] Q-001` · Status: draft

## Purpose
Configure per-stage workflows (5 modes), due dates, `Merge Duplicates`, `Remove Non-RCTs`, `Show Likely Includes First`, Reviewer/Judicator blinding, LibKey university selection, `Enable PICOS`, and custom Exclude Reasons (`[doc SRC-005]`, `[doc SRC-006]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-005]`–`[doc SRC-011]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-001`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Workflow & Toggles | Per-stage workflow dropdowns + Preferences switches + `LibKey` + `Exclude Reasons` editor | — | [doc SRC-005], [doc SRC-006] |
| 2 | Manage Criterion | PICOS inclusion/exclusion descriptions feeding priority screening | — | [doc SRC-005] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New project before citation upload | Empty batch table; `Upload Articles` prompt | [doc SRC-008] |
| Typical | Active dual-review project | Dashboard counters + `ARCTIC` updates | [doc SRC-007] |
| Error | Incomplete required RoB/Extraction fields (`*`) | Warning dialog prompting checklist review + `Refresh` icon | [doc SRC-010] |
| Plan-gated | Free tier clicking `Ask AI` or `LibKey` | Restricted `Ask AI` access / licensed-user section | [doc SRC-002], [doc SRC-006] |

## Not tested
- Live authenticated `picoportal.net` DOM, ASP.NET XHR payloads, and `View Criteria` modal vs side-pane layout (`Q-001`, `Q-011`).
