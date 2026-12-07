# S-005 Title & Abstract Screening
Features: F-004, F-005, F-006, F-010 · URL: `Title-Abstracts [inf] Q-001` · Status: draft

## Purpose
Left study list with top-right filter/AI/search controls; center-right displays single or `Ctrl+Click`/`Shift+Down` multi-selected abstracts simultaneously; bottom dock has green Include, red Exclude (with criterion prompt), `Duplicate`, `Assign to user`, and `Use AI decisions` (`[doc SRC-006]`, `[doc SRC-007]`, `[doc SRC-008]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-003]`, `[doc SRC-007]`, `[doc SRC-009]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-001`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Left study column | Study cards, duplicate count badge, 3 top-right buttons (AI, Search, Filters) | C-002, C-003 | [doc SRC-006], [doc SRC-007] |
| 2 | Abstract viewport | Single or simultaneous multi-abstract `Bulk View` + keyword highlight + bottom-left black AI suggestion badge | C-002 | [doc SRC-007], [doc SRC-014] |
| 3 | Bottom decision dock | Green Include, Red Exclude (+ criterion), `Use AI decisions`, `Assign to user` | C-002 | [doc SRC-003], [doc SRC-008], [doc SRC-011] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | Fresh account (`Demo Asthma Review` seeded) or pre-import project | Demo project or empty study queue | [doc SRC-003] |
| Typical | Active project | Split study list + abstract/PDF + tags/filters | [doc SRC-007], [doc SRC-009] |
| Plan-gated | `Basic` Free user clicking AI screening / AI extraction / `Assign to user` | `Silvi Plus` feature gate | [doc SRC-008], [doc SRC-010], [doc SRC-011] |
| No permission | Non-owner viewing `Filters -> Suggestions` | AI suggestions hidden for non-owners | [doc SRC-015] |

## Not tested
- Live authenticated `app.silvi.ai` DOM, keyboard shortcuts, and PDF highlight bounding-box APIs (`Q-001`, `Q-004`).
