# S-003 Manage Projects & Role Dashboards
Features: F-002, F-003, F-015 · URL: `Manage Projects / Main Dashboard / My Articles [inf] Q-001` · Status: draft

## Purpose
Role-adaptive dashboards: `Manage Projects` list, `Main Dashboard` (Owner/Co-Owner with speed/hours/accuracy/ARCTIC notifications), and `My Articles` (Reviewer/Principal Reviewer/Judicator/Librarian) (`[doc SRC-007]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-005]`–`[doc SRC-011]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-001`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Stage counters | Pending, Included, Excluded, Pending Conflicts, Duplicates, Supplemental Records, In Review | C-001 | [doc SRC-007] |
| 2 | Lead analytics & ARCTIC | Team Member Metrics (accuracy, speed, last login) + `ARCTIC Notifications` | C-001 | [doc SRC-007] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New project before citation upload | Empty batch table; `Upload Articles` prompt | [doc SRC-008] |
| Typical | Active dual-review project | Dashboard counters + `ARCTIC` updates | [doc SRC-007] |
| Error | Incomplete required RoB/Extraction fields (`*`) | Warning dialog prompting checklist review + `Refresh` icon | [doc SRC-010] |
| Plan-gated | Free tier clicking `Ask AI` or `LibKey` | Restricted `Ask AI` access / licensed-user section | [doc SRC-002], [doc SRC-006] |

## Not tested
- Live authenticated `picoportal.net` DOM, ASP.NET XHR payloads, and `View Criteria` modal vs side-pane layout (`Q-001`, `Q-011`).
