# S-007 Abstract & Full-Text Screening
Features: F-006, F-007 · URL: `Pending Screening / Pending Review [inf] Q-001` · Status: draft

## Purpose
Core screening workstation: `CiteID`, `Auto Advance`, PICO color keyword `Highlights` selector, `View Criteria` / `Project Files` modals, `LibKey` PDF / embedded PDF viewer, `Article Analysis` (RCT/language), `Tags`, `Notes`, `Ask AI`, `Supplemental Links/PDFs`, and `Yes` (`Y`) / `Maybe` (`M`) / `Exclude` (`X`) + PICOS buttons (`[doc SRC-009]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-005]`–`[doc SRC-011]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-001`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Top nav & toolbar | `Previous`/`Next`, `Auto Advance` blue slider, `Highlights` dropdown, `View Criteria`, `Help` | C-002 | [doc SRC-009] |
| 2 | Citation & PDF pane | DOI, `CiteID`, Title, Authors, Abstract (color-coded keywords), `LibKey`/PDF viewer, `More Info` JSON | C-002, C-004 | [doc SRC-009] |
| 3 | Right decision & tags pane | `Yes` (`Y`), `Maybe` (`M`), `Exclude` (`X`) + PICOS/custom reasons, `Tags`, `Notes`, `Ask AI` | C-002 | [doc SRC-009] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New project before citation upload | Empty batch table; `Upload Articles` prompt | [doc SRC-008] |
| Typical | Active dual-review project | Dashboard counters + `ARCTIC` updates | [doc SRC-007] |
| Error | Incomplete required RoB/Extraction fields (`*`) | Warning dialog prompting checklist review + `Refresh` icon | [doc SRC-010] |
| Plan-gated | Free tier clicking `Ask AI` or `LibKey` | Restricted `Ask AI` access / licensed-user section | [doc SRC-002], [doc SRC-006] |

## Not tested
- Live authenticated `picoportal.net` DOM, ASP.NET XHR payloads, and `View Criteria` modal vs side-pane layout (`Q-001`, `Q-011`).
