# S-002 Login, Register & Terms Gate
Features: F-001, F-013 · URL: `#login-modal (/index.php)` · Status: draft

## Purpose
Modal-based authentication, account creation (`Name`, `Lastname`, `Email`), password recovery, and mandatory CADIMA Terms acceptance gate (`[doc SRC-001]`, `[doc SRC-006]`).

## Entry points
- See `inventory/screens.md` for navigation entry points (`[doc SRC-001]`, `[doc SRC-004]`, `[doc SRC-006]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-002`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Login modal | `Email *`, `Password *`, `Create account?`, `Forgotten password?`, `Login` submit | C-001 | [doc SRC-001] |
| 2 | Registration modal | `Name`, `Lastname`, `Email`, `Submit` | C-001 | [doc SRC-001] |
| 3 | Terms modal | `I have read and do accept the CADIMA terms and conditions?`, link to `CADIMA_terms_and_conditions.pdf`, `Accept` / `Cancel` | C-001 | [doc SRC-001], [doc SRC-005] |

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
