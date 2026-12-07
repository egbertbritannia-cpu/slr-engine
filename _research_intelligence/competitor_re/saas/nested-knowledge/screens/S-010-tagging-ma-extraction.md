# S-010 Tagging & Meta-Analytical Extraction Workspace
Features: F-011, F-012, F-013 · URL: `/nests/:id/extraction` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Executes qualitative tagging (with Standard keyword or Adaptive LLM recommendations + in-text annotations) and quantitative Meta-Analytical Extraction (`Single` or `Dual MA Extraction`, Continuous/Dichotomous/Categorical outcomes, or `Smart MA Extraction` on `<30` studies with full-text tables) [doc SRC-004], [doc SRC-005], [doc SRC-027].

## Entry points
- Nest sidebar `Tagging` or `MA Extraction`.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Document Pane | Study abstract, full-text PDF, or supplement with highlighted annotations | C-003 | [doc SRC-004] |
| 2 | Tagging / MA Form Pane | Tag Hierarchy checkboxes/selects + AI suggestions (`Accept`/`Reject`) or Intervention Arm x Data Element numeric inputs | C-004 | [doc SRC-004], [doc SRC-005] |
| 3 | Smart MA Trigger | Gold `Extract` button (checks `<30` included studies with full-text tables) | - | [doc SRC-005] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| SMAE Blocked | >=30 included studies or no full-text tables | Smart MA Extraction unsupported/ineffective above 29 studies | [doc SRC-005] |
| Dual MA Mode | Enabled in Nest Settings | Independent extraction by 2 reviewers + reconciliation | [doc SRC-005], [doc SRC-027] |

## Rules
- R-017, R-018 [doc SRC-004], [doc SRC-005].

## Not tested
- Exact PDF table cell coordinate linking in High Fidelity Mode vs SMAE (L4 observe-only).
