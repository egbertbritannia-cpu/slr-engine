# S-007 Screening Configuration & Smart Screener
Features: F-006, F-008, F-009 · URL: `/nests/:id/screening/configure` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Configures hierarchical exclusion reasons, Criteria-Based Screening questions (or `Smart Config` auto-generated criteria via `C-002`), `Smart Screener` generation (`Abstract` <=5,000 / `Full Text` <=1,000; `Refresh`; `Unscreened Records Only`; `Annotations Required`), and `Thresholding` bulk-apply preview [doc SRC-001], [doc SRC-003].

## Entry points
- `Configure Screening` gear icon in `C-001`.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Top AI Action Bar | `Smart Screener` (`Generate`), `Smart Config` (`C-002`), `Thresholding` | C-002 | [doc SRC-001], [doc SRC-003] |
| 2 | Criteria & Exclusion Tree | Abstract criteria, Full-Text criteria, hierarchical Exclusion Reasons | - | [doc SRC-003], [doc SRC-007] |
| 3 | Thresholding Modal | Scope (`Abstract`/`Full Text`/`Both`), Yes-count threshold, preview Included vs Excluded counts, `Apply Threshold` | - | [doc SRC-003] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Over Cap | >5,000 abstracts or >1,000 full texts | Smart Screener generation limit enforced | [doc SRC-003] |
| Preview | Configure Thresholding | Live preview of records above/below threshold | [doc SRC-003] |

## Rules
- R-007, R-011, R-012 [doc SRC-003], [doc SRC-007].

## Not tested
- Live Smart Screener background job progress and latency per 1,000 abstracts (L4 observe-only).
