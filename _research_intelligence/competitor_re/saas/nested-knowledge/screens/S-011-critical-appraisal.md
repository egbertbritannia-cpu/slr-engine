# S-011 Critical Appraisal & Smart Critical Appraisal
Features: F-014, F-015 · URL: `/nests/:id/appraisal` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Assesses study risk of bias and methodological quality across 9 supported systems (`SIGN 2011/2019`, `Cochrane RoB v1/v2`, `JBI 2020`, `Newcastle-Ottawa`, `ROBINS-I`, `QUADAS-2`, `ROBIS`, `RoBIAS`, `RoBOAS`) in `Single` or `Dual` mode at `Entire Study` or `Outcome` scope, assisted by `Smart Critical Appraisal (SCA)` [doc SRC-013], [doc SRC-020].

## Entry points
- Nest sidebar `Critical Appraisal` (populated only with included studies).

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | System Tabs | Selectable tabs for each enabled appraisal checklist | - | [doc SRC-013] |
| 2 | Study / Outcome Form | Autosaving checklist items, rationale comments, SCA suggested answers + PDF annotations | C-003 | [doc SRC-013], [doc SRC-020] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| SCA Protected | Human decision already recorded | SCA never overwrites existing human appraisal judgments | [doc SRC-020] |
| Dual Appraisal | Dual Critical Appraisal enabled | Two independent reviewers + reconciliation | [doc SRC-013] |

## Rules
- R-019, R-020 [doc SRC-013], [doc SRC-020].

## Not tested
- Live autosave debounce timing and multi-outcome RoB 2 domain aggregation logic (L4 observe-only).
