# S-008 Full-Text Triage
Features: F-007 · URL: `Full-Text Triage > Pending [inf] Q-001` · Status: draft

## Purpose
Optional intermediate stage classifying included records into study-type batches (e.g., `RCT`, `Cohort`) so reviewers can process homogeneous batches in Full-Text, RoB, or Data Extraction (`[doc SRC-009]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-005]`–`[doc SRC-011]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-001`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Triage selector & batch dialog | Custom study-type options + skip/exclude + batch picker popup on entering Full-Text/RoB/Extraction | — | [doc SRC-009] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New project before citation upload | Empty batch table; `Upload Articles` prompt | [doc SRC-008] |
| Typical | Active dual-review project | Dashboard counters + `ARCTIC` updates | [doc SRC-007] |
| Error | Incomplete required RoB/Extraction fields (`*`) | Warning dialog prompting checklist review + `Refresh` icon | [doc SRC-010] |
| Plan-gated | Free tier clicking `Ask AI` or `LibKey` | Restricted `Ask AI` access / licensed-user section | [doc SRC-002], [doc SRC-006] |

## Not tested
- Live authenticated `picoportal.net` DOM, ASP.NET XHR payloads, and `View Criteria` modal vs side-pane layout (`Q-001`, `Q-011`).
