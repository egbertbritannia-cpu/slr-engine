# S-001 Public Landing & Registry
Features: F-001, F-012, F-014 · URL: `/index.php, /index.php/area/evidenceSynthesisDatabase` · Status: draft

## Purpose
Public marketing entry, workshop signup, FAQ/About links, and searchable paginated table of `1,768` public evidence syntheses (`[doc SRC-001]`, `[doc SRC-004]`).

## Entry points
- See `inventory/screens.md` for navigation entry points (`[doc SRC-001]`, `[doc SRC-004]`, `[doc SRC-006]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-002`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Top nav bar | Services, Related Projects, Login, Help, FAQ, About, Access CADIMA | C-001 | [doc SRC-001] |
| 2 | Registry table | Paginated table (`10`/`50`/`100`/`300`/`500`/`1000` per page), sortable by `Title` & `Evidence`, Download dropdown (`Protocol`, `Final review`), Status & Last update | — | [doc SRC-004] |
| 3 | Maintenance/Backup banner | Footer `CADIMA vers. 3.0 - Oct 2026`, `Powered by Yii Framework`, cookie notice | C-001 | [doc SRC-001], [doc SRC-004] |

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
