# S-009 Multi-Stage Screening & Conflict View
Features: F-007, F-008 · URL: `/index.php/review/screening/:id [inf] Q-002` · Status: draft

## Purpose
Allocated independent/parallel screening across Title, Abstract, and Full-Text stages with bulk PDF upload (~500/batch), co-displayed selection criteria, exclusion reason logging, and reviewer conflict resolution (`[doc SRC-001]`, `[doc SRC-006]`).

## Entry points
- See `inventory/screens.md` for navigation entry points (`[doc SRC-001]`, `[doc SRC-004]`, `[doc SRC-006]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-002`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Record viewer | Co-displayed title, abstract, and uploaded full-text PDF | C-003 | [doc SRC-006], [doc SRC-008] |
| 2 | Criteria & Rating bar | Binary Include/Exclude + criterion-linked rejection reason + conflict flag | C-003 | [doc SRC-006], [doc SRC-008] |
| 3 | Bulk PDF uploader | Batch upload PDFs linked to full-text records | — | [doc SRC-001], [doc SRC-002] |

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
