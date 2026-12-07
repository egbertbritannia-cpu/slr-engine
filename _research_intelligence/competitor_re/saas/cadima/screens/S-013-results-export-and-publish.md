# S-013 Results Export & Publishing
Features: F-011, F-012 · URL: `/index.php/review/export/:id [inf] Q-002` · Status: draft

## Purpose
Download PRISMA `.docx` flow diagram, per-database/merged `.xlsx` & RIS reference lists, consistency/screening `.xlsx` logs, extraction/appraisal `.xlsx`, and upload final synthesis files for public listing (`[doc SRC-006]`, `[doc SRC-007]`).

## Entry points
- See `inventory/screens.md` for navigation entry points (`[doc SRC-001]`, `[doc SRC-004]`, `[doc SRC-006]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-002`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Export buttons | PRISMA `.docx`, reference lists (`.xlsx`/RIS), screening logs (`.xlsx`), appraisal/extraction (`.xlsx`) | — | [doc SRC-007] |
| 2 | Public synthesis uploader | Upload `.xlsx`/`.docx`/`.pdf` and toggle third-party visibility on `S-001` | — | [doc SRC-004], [doc SRC-007] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | Initial review / unticked search strings (`S-006`) or skipped study split (`S-010`) | Empty table notice ("No references do show up" / "No studies are displayed") | [doc SRC-002] |
| Loading | Around 18:00 CET/CEST daily backup | ~15 min degraded latency | [doc SRC-002] |
| Typical | Active synthesis workspace | Populated step form or Yii grid | [doc SRC-004], [doc SRC-006] |
| Error | Invalid input or server failure | `ERROR: Unknown error! Code:` modal or `Oh snap!` alert | [doc SRC-001], [doc SRC-004] |
| No permission | Non-`RC` user on coordinator-only lock/allocation | Coordinator actions restricted to `RC` | [doc SRC-007] |

## Not tested
- Live interactive DOM states, exact Yii field validation regexes, and authenticated network requests (`Q-002`, L4 observe-only constraint).
