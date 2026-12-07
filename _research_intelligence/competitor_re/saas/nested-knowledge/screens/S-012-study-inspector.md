# S-012 Study Inspector & Bulk Actions
Features: F-016 · URL: `/nests/:id/inspector` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Search, multi-filter, inspect, edit, export, and bulk-modify all studies in a Nest across bibliographic metadata, external IDs (NCT/Embase/PMC/PMID/DOI), workflow states, inclusion probabilities, and Boolean tag expressions [doc SRC-019], [doc SRC-027].

## Entry points
- Nest sidebar `Study Inspector`, or `Results: ####` link from `S-005`.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Filter Bar | Layered & Advanced Boolean filters, negation (`-` red toggle), `Saved Views` | C-006 | [doc SRC-019] |
| 2 | Study Table & Bulk Toolbar | Customizable columns, `Ref ID`, `Bulk Actions` (Screen/Tag/Unpaywall/Embase Sync/Upload/Delete), `Download` | - | [doc SRC-010], [doc SRC-019], [doc SRC-027] |
| 3 | Study Modal | Inline modal to Screen, Tag, MA Extract, Appraise, edit metadata, download PDF | C-003 | [doc SRC-019] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Negated Filter | Click circle icon next to filter | Red `-` badge inverting filter match | [doc SRC-019] |
| Typical | Filtered subset | Matching studies + bulk action menu | [doc SRC-019] |

## Rules
- R-021 [doc SRC-019].

## Not tested
- Maximum bulk-action batch size and saved-view sharing scope (user vs nest) (L4 observe-only).
