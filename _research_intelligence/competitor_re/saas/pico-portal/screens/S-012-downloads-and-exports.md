# S-012 Downloads & Export Dashboard
Features: F-012 · URL: `Downloads / Export Dashboard [inf] Q-001` · Status: draft

## Purpose
Triggers 8 export types (`Citations` 6 formats, `Keyword Frequency` instant `.xlsx`, `Tagged Citations`, `Risk of Bias`, `Data Extraction`, `Snowball Report` Backward/Forward, `Team Analytics`, `AI Responses`) via email link or `Export Dashboard` (`[doc SRC-011]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-005]`–`[doc SRC-011]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-001`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Downloads menu & Export Dashboard | Export modal (All vs Adjudicated Only) + async download status table | C-005 | [doc SRC-011] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New project before citation upload | Empty batch table; `Upload Articles` prompt | [doc SRC-008] |
| Typical | Active dual-review project | Dashboard counters + `ARCTIC` updates | [doc SRC-007] |
| Error | Incomplete required RoB/Extraction fields (`*`) | Warning dialog prompting checklist review + `Refresh` icon | [doc SRC-010] |
| Plan-gated | Free tier clicking `Ask AI` or `LibKey` | Restricted `Ask AI` access / licensed-user section | [doc SRC-002], [doc SRC-006] |

## Not tested
- Live authenticated `picoportal.net` DOM, ASP.NET XHR payloads, and `View Criteria` modal vs side-pane layout (`Q-001`, `Q-011`).
