# S-010 Analysis Tables, Plots & PRISMA
Features: F-012, F-013 · URL: `Analysis [inf] Q-001` · Status: draft

## Purpose
Structured data table (and sub-tables) of all approved tags & RoB scores, interactive plotting, PRISMA flow chart, and top-right `Download` (CSV / Excel) (`[doc SRC-009]`, `[doc SRC-012]`, `[doc SRC-014]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-003]`, `[doc SRC-007]`, `[doc SRC-009]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-001`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Data table & sub-tables | Columns per tag + RoB overall judgement + `Download` CSV/Excel | C-005 | [doc SRC-009], [doc SRC-014] |
| 2 | Plots & PRISMA | In-app data plots + PRISMA flow chart | C-005 | [doc SRC-001], [doc SRC-014] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | Fresh account (`Demo Asthma Review` seeded) or pre-import project | Demo project or empty study queue | [doc SRC-003] |
| Typical | Active project | Split study list + abstract/PDF + tags/filters | [doc SRC-007], [doc SRC-009] |
| Plan-gated | `Basic` Free user clicking AI screening / AI extraction / `Assign to user` | `Silvi Plus` feature gate | [doc SRC-008], [doc SRC-010], [doc SRC-011] |
| No permission | Non-owner viewing `Filters -> Suggestions` | AI suggestions hidden for non-owners | [doc SRC-015] |

## Not tested
- Live authenticated `app.silvi.ai` DOM, keyboard shortcuts, and PDF highlight bounding-box APIs (`Q-001`, `Q-004`).
