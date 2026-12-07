# S-006 Duplicate Review Queue & Diff Modal
Features: F-005 · URL: `/nests/:id/duplicates` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Audits records automatically removed by AutoLit's deduplication engine (matching DOI, PMID, PMCID, title) via a reviewable queue showing `Duplicate` (within-search) vs `Match` (cross-search), spreadsheet export, side-by-side red field diffs, `Fill Fields` merge, and `Keep Both Records Separately` override [doc SRC-006].

## Entry points
- `Literature Search` -> `Duplicate Review`.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Queue Toolbar | `Download Queue` (spreadsheet), `Clear Queue` (permanent purge) | - | [doc SRC-006] |
| 2 | Duplicate Table | Rows showing kept record vs removed duplicate, type (`Duplicate` \| `Match`), single dedup reason | - | [doc SRC-006] |
| 3 | Duplicate Review Modal | Side-by-side metadata with red diff highlights, `Fill Fields` merge, `Keep Both Records Separately`, `Keep only this record`, inline edit | - | [doc SRC-006] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Populated Queue | Multi-database search added | Auto-removed pairs awaiting optional audit | [doc SRC-006] |
| Cleared | Clicking `Clear Queue` | Queue permanently emptied (optional to advance workflow) | [doc SRC-006] |

## Rules
- R-005, R-006 [doc SRC-006].

## Not tested
- Exact fuzzy title similarity threshold (`Q-002`) and bulk selection checkboxes in queue (L4 observe-only).
