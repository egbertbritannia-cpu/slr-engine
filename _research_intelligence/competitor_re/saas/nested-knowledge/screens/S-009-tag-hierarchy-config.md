# S-009 Tag Hierarchy Configurator & Smart Tags
Features: F-011, F-012 · URL: `/nests/:id/tagging/configure` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Configures the ontological Tag Hierarchy (`C-004`) including `Standard` tags, `Form-based` question types (`Single Apply`, `Single Select`, `Multiple Select`), `Interventions`, and `Data Elements` (yellow), and launches `Core Smart Tags` (`PICOs`, `Study Type`, `Location`, `Size`), `Smart Config`, and Enterprise `Adaptive Smart Tags` (`High Fidelity Mode`, `Recommend` vs `Apply`) [doc SRC-001], [doc SRC-004], [doc SRC-024], [doc SRC-027].

## Entry points
- Gear icon next to `Tagging` or `MA Extraction` in `C-001`.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | AI Toolbar | `Core`, `Adaptive`, `Smart Config` (`C-002`) buttons | C-002 | [doc SRC-001], [doc SRC-004], [doc SRC-024] |
| 2 | Tag Tree Builder | Hierarchical nodes (`Standard`, `Intervention`, `Data Element`: Continuous/Dichotomous/Categorical), aliases, descriptions | C-004 | [doc SRC-024], [doc SRC-027] |
| 3 | AST Modal | Scope (`Abstracts`/`Full Texts`/`Supplements`), Filters, `Annotations required`, `High Fidelity Mode`, `Recommend` vs `Apply` | - | [doc SRC-004] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Smart Tags Off | Disabled in Nest Settings | `Core` & `Adaptive` controls disabled; recommendations hidden | [doc SRC-004], [doc SRC-024] |
| Limit Check | >250k abstract or >50k full-text tag questions | Generation capped by question count | [doc SRC-004] |

## Rules
- R-015, R-016, R-017 [doc SRC-004], [doc SRC-024].

## Not tested
- Drag-and-drop tag reordering behavior when tags already have extracted child values (L4 observe-only).
