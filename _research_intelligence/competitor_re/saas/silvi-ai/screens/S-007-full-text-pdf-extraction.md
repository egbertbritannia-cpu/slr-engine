# S-007 Full-Text PDF & Tagging
Features: F-007, F-008, F-009 · URL: `Full Text [inf] Q-001` · Status: draft

## Purpose
3-column integrated workspace: left included-study list, center embedded PDF viewer (auto OA fetch + `Browse files` upload + DOI click + `Edit` abstract), right column showing extracted tags & AI suggestions (`Let AI extract`, `Add data`, `Approve`) (`[doc SRC-009]`, `[doc SRC-010]`, `[doc SRC-013]`, `[doc SRC-014]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-003]`, `[doc SRC-007]`, `[doc SRC-009]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-001`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Study list & PDF pane | Study list next to embedded PDF with text highlight selection | C-001, C-004 | [doc SRC-009], [doc SRC-014] |
| 2 | Right extraction column | Extracted tags; click tag -> scrolls/jumps to highlighted paragraph; `Approve` / delete | C-004 | [doc SRC-010] |
| 3 | Bottom AI/manual bar | Black `Let AI extract` button (Plus), `Add data` button | C-004 | [doc SRC-009], [doc SRC-010] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | Fresh account (`Demo Asthma Review` seeded) or pre-import project | Demo project or empty study queue | [doc SRC-003] |
| Typical | Active project | Split study list + abstract/PDF + tags/filters | [doc SRC-007], [doc SRC-009] |
| Plan-gated | `Basic` Free user clicking AI screening / AI extraction / `Assign to user` | `Silvi Plus` feature gate | [doc SRC-008], [doc SRC-010], [doc SRC-011] |
| No permission | Non-owner viewing `Filters -> Suggestions` | AI suggestions hidden for non-owners | [doc SRC-015] |

## Not tested
- Live authenticated `app.silvi.ai` DOM, keyboard shortcuts, and PDF highlight bounding-box APIs (`Q-001`, `Q-004`).
