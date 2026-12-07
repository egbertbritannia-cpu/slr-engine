# S-008 Selection Criteria & Kappa Check
Features: F-006 · URL: `/index.php/review/consistency/:id [inf] Q-002` · Status: draft

## Purpose
Define inclusion/exclusion criteria, select team members for pilot consistency check on a random sample, compute Cohen's $\kappa$, and mark criteria list as `final` (`[doc SRC-006]`, `[doc SRC-007]`).

## Entry points
- See `inventory/screens.md` for navigation entry points (`[doc SRC-001]`, `[doc SRC-004]`, `[doc SRC-006]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-002`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Criteria editor | Add/edit selection criteria (`RC` sets final lock) | C-003 | [doc SRC-007] |
| 2 | Kappa pilot panel | Team member selector, random sample rating queue, computed Cohen's $\kappa$ score | C-004 | [doc SRC-006], [doc SRC-007] |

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
