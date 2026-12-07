# S-004 Review Dashboard & Step Menu
Features: F-002 · URL: `/index.php/review/dashboard/:id [inf] Q-002` · Status: draft

## Purpose
Central workspace hub showing stepwise review menu (`Protocol`, `Literature search`, `Study selection`, `Data extraction`, `Critical appraisal`, `Presenting data`) with built-in methodological prompts (`[doc SRC-006]`).

## Entry points
- See `inventory/screens.md` for navigation entry points (`[doc SRC-001]`, `[doc SRC-004]`, `[doc SRC-006]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-002`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Left/top step menu | Ordered lifecycle menu items and submenus | C-002 | [doc SRC-006] |
| 2 | Explanatory prompt box | Inline CEE/JKI methodological guidance per stage | C-002 | [doc SRC-006] |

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
