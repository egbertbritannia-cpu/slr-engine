# S-004 Nest Home, Protocol & Activity (Kappa)
Features: F-010, F-024 · URL: `/nests/:id` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Nest overview hosting the Nest Protocol, background task status bar (3-bars icon), User Contributions, and the `Activity -> Screening Agreement` modal reporting live Cohen's kappa ($\kappa$) across reviewer pairs and screening passes [doc SRC-005], [doc SRC-014].

## Entry points
- Selecting a Nest from `S-002`.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Nest Left Sidebar | `Nest Home`, `Activity`, `Protocol`, `Literature Search`, `Screening`, `Tagging`, `MA Extraction`, `Critical Appraisal`, `Study Inspector`, `Editors`, `Settings`, `Synthesis` | C-001 | [doc SRC-001], [doc SRC-005] |
| 2 | Activity & Kappa Modal | `User Contributions`, `Screening Agreement` modal (`Other Reviewers` dropdown, Abstract vs Full Text toggle, live $\kappa$) | - | [doc SRC-014] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Dual Mode Active | Dual Screening enabled + multiple screeners | Live Cohen's $\kappa$ and agreement breakdown | [doc SRC-014] |
| Single Screening | Standard mode | Screening Agreement kappa unavailable/blank | [doc SRC-014] |

## Rules
- R-014

## Not tested
- Exact $\kappa$ calculation formula for >2 reviewers or adjudicated overrides (L4 observe-only).
