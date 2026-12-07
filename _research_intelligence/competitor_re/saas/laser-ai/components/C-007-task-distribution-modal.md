# C-007 Task Distribution & Workload Slider Modal
Product name: Screening Tasks distribution · Used in: S-007, S-010 · Status: L4-doc-reconstructed

## Anatomy
| # | Part | Content | Evidence |
|---|---|---|---|
| 1 | Distribution Mode Toggle | `Non-automated` (manual per batch) vs `Automated` (irreversible auto-assign on new batches) | [doc SRC-020] |
| 2 | Strategy Selector | `Proportional assignment`, `Individual assignment` (padlock unlock + per-user sliders), `Open pool of tasks` (users or roles) | [doc SRC-020] |

## States
| State | Visual change | Evidence |
|---|---|---|
| Locked Sliders | Requires clicking Padlock icon before adjusting per-researcher task sliders | [doc SRC-020] |
| Automated Active | Irreversible flag once enabled | [doc SRC-020] |

## Not tested
- Validation error copy when total individual slider counts do not equal batch count (L4 observe-only).
