# S-007 TiAb Stage Dashboard
Features: F-006, F-007, F-010 · URL: `/projects/:id/screening/tiab` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Configures and monitors Title & Abstract screening: screening method (single/double), Screening Instruction & AI Decision Logic Generator, Task Distribution (`C-007`), Stage Statistics, and `IN vs OUT` / `OUT vs OUT` Conflict Resolution [doc SRC-003], [doc SRC-017], [doc SRC-020].

## Entry points
- Sidebar `Title and abstract` stage tab or dashboard card in `S-004`.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Instruction & Decision Logic Setup | Narrative eligibility editor, AI `Decision Logic Generator` draft preview, exclusion reasons | C-004 | [doc SRC-003], [doc SRC-014] |
| 2 | Task Distribution Panel | `Screening Tasks` CTA (disabled until instruction & user count valid) -> opens `C-007` | C-007 | [doc SRC-020] |
| 3 | Conflicts & Stage Statistics | Conflict count, `IN vs OUT` & `OUT vs OUT` strategy selector, reviewer breakdown, `Average task time` beta metric | - | [doc SRC-014], [doc SRC-017] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Disabled CTA | No instruction uploaded or double screening with 1 user | `Screening Tasks` button disabled | [doc SRC-020] |
| Typical | Active screening stage | Progress stats, conflict queue, redistribution controls | [doc SRC-017], [doc SRC-020] |

## Rules
- R-007, R-008, R-009, R-010, R-013, R-014 [doc SRC-003], [doc SRC-017], [doc SRC-020].

## Not tested
- Live UI transitions of instruction versioning and average task time calculation (L4 observe-only).
