# S-008 Screening Workspace & Adjudication Queue
Features: F-006, F-007, F-008, F-009, F-010 · URL: `/nests/:id/screening` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Executes Standard, Two-Pass, Dual, Robot, and Smart Screening with `RoboPICO` PICO highlighting (`C-005`), blinded peer full-text upload status (`Show Anyways` toggle), Smart Screener Yes/No annotations, and Admin `Adjudicate Screening` (`Auto-Adjudicate` in `Any`/`Exact`/`Shared` modes) [doc SRC-001], [doc SRC-003], [doc SRC-007].

## Entry points
- Nest sidebar `Screening` or `Adjudicate Screening` (Admin only).

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Record & Abstract Pane | Title, Abstract with `RoboPICO` highlights & custom keyword highlights, full-text viewer (`Show Anyways` in Dual) | C-005 | [doc SRC-001], [doc SRC-007] |
| 2 | Decision & Criteria Panel | `Advance`/`Include`, `Exclude` + reasons, prior reviewer counter (`0`/`1`/`2`), editable Smart Screener Yes/No form | - | [doc SRC-003], [doc SRC-007] |
| 3 | Adjudication Toolbar | `Auto-adjudicate {x} studies` (`Any` \| `Exact` \| `Shared`) and disagreement resolver | - | [doc SRC-007] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Dual Blinded | Dual mode + peer uploaded PDF | Full-text upload status hidden behind `Show Anyways` to avoid bias | [doc SRC-007] |
| Robot Active | >=50 adjudicated & >=10 inclusions | Robot Screener fills 2nd reviewer seat automatically | [doc SRC-001], [doc SRC-002] |

## Rules
- R-008, R-009, R-010, R-012, R-013 [doc SRC-001], [doc SRC-002], [doc SRC-003], [doc SRC-007].

## Not tested
- Keyboard shortcuts in Screening queue and PDF upload lag (L4 observe-only).
