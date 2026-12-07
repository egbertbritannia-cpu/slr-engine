# S-011 Data Extraction (Online & Excel)
Features: F-009 · URL: `/index.php/review/extraction/:id [inf] Q-002` · Status: draft

## Purpose
Define extraction columns, mark columns informing critical appraisal, enter values online or download/re-upload `.xlsx` extraction matrix (`[doc SRC-006]`, `[doc SRC-007]`).

## Entry points
- See `inventory/screens.md` for navigation entry points (`[doc SRC-001]`, `[doc SRC-004]`, `[doc SRC-006]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-002`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Schema builder | Define columns + toggle `relevant for critical appraisal` | — | [doc SRC-006], [doc SRC-007] |
| 2 | Online extraction form | Per-study form fields for manual entry | — | [doc SRC-006] |
| 3 | Excel round-trip widget | Download `.xlsx` sheet / upload completed `.xlsx` | C-005 | [doc SRC-006], [doc SRC-007] |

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
