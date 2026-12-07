# S-013 Results: PRISMA & Flexible Extraction Analysis
Features: F-020, F-021, F-022 · URL: `/projects/:id/results` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Aggregates review outcomes into an auto-populated PRISMA Flow Diagram (SVG/JPG export), `Simplified` vs `Statistical` CSV extraction exports, and the `Flexible Extraction Analysis` pivot workspace (grouping, frozen columns, type casting, saved views) [doc SRC-010], [doc SRC-014], [doc SRC-018], [doc SRC-024].

## Entry points
- Sidebar `Results` tab (`C-001`).

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | PRISMA Flow Diagram | Auto-filled counts (screened, excluded by reason, sought/not retrieved, included), manual DB/other inputs, stage rename, SVG/JPG export | - | [doc SRC-010] |
| 2 | Extraction Summary | `Simplified` vs `Statistical` view toggle, QA/year/reference filters, `Export Current Data` CSV | - | [doc SRC-018] |
| 3 | Flexible Extraction Analysis | `Unselected values`, `Values shown in the sheet` (Frozen vs Scrollable), `Group by` (`Study ID`, `Study Arm Name`, `Country`), `Filter`, `Order by`, `Save view` | - | [doc SRC-014], [doc SRC-024] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Typical | Extracted studies present | Interactive grouped table + live PRISMA counts | [doc SRC-010], [doc SRC-024] |
| Filtered | Numerical filter on text-typed field | Numerical filter options greyed out until user switches `A` -> `123` type icon | [doc SRC-024] |

## Rules
- R-024, R-025 [doc SRC-010], [doc SRC-024].

## Not tested
- Large-dataset (>1,000 studies) pivot rendering performance and exact Statistical CSV multi-table schema (L4 observe-only).
