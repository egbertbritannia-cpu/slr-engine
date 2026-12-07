# S-009 Risk of Bias Config & Assessment
Features: F-008, F-010 · URL: `Settings > Risk of Bias & Pending Risk of Bias [inf] Q-001` · Status: draft

## Purpose
Configure Excel templates, 4 question types, `Domains`, repeating `Sets`/`Tabs`, `Enable AI Query` (Support-run); assess studies side-by-side with full-text PDF, green-check autosave, and red `*` required fields (`[doc SRC-010]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-005]`–`[doc SRC-011]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-001`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Config & Preview | Template upload, `Domains`, `Sets`/`Tabs`, `Enable AI Query`, live form `Preview` | C-003 | [doc SRC-010] |
| 2 | Split RoB workspace | Left PDF (`Full Screen` button) + Tags/Notes; Right form with green-check autosave & `Completed` | C-004 | [doc SRC-010] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New project before citation upload | Empty batch table; `Upload Articles` prompt | [doc SRC-008] |
| Typical | Active dual-review project | Dashboard counters + `ARCTIC` updates | [doc SRC-007] |
| Error | Incomplete required RoB/Extraction fields (`*`) | Warning dialog prompting checklist review + `Refresh` icon | [doc SRC-010] |
| Plan-gated | Free tier clicking `Ask AI` or `LibKey` | Restricted `Ask AI` access / licensed-user section | [doc SRC-002], [doc SRC-006] |

## Not tested
- Live authenticated `picoportal.net` DOM, ASP.NET XHR payloads, and `View Criteria` modal vs side-pane layout (`Q-001`, `Q-011`).
