# FL-004 Meta-Analytical Extraction & Automated NMA
User goal: Extract quantitative arm-by-outcome data and generate live pooled estimates, Forest Plots, and Network Meta-Analysis. · Features: F-013, F-018 · Status: L4-doc-reconstructed

Happy path: ~7 clicks (`Settings` toggle MA -> `Configure Interventions/Data Elements` -> `Extract` or `SMAE` -> `Synthesis` -> `Quantitative` -> `NMA`) [doc SRC-005], [doc SRC-017], [doc SRC-018].

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-014 / S-009 | Toggle on `MA Extraction` and define `Intervention` hierarchy + `Data Elements` (yellow: Continuous/Dichotomous/Categorical) | Adds `MA Extraction` to Nest sidebar (`C-001`) | [doc SRC-005], [doc SRC-027] |
| 2 | S-010 | Enter quantitative values (`Single`/`Dual`) or trigger `Smart MA Extraction` (`<30` studies with full-text tables) | Extracts & harmonizes arm/outcome numbers linked to source tables (`R-018`) | [doc SRC-005] |
| 3 | S-013 | Open `Quantitative Synthesis` -> toggle `Random`/`Fixed Effects`, `Table`/`Visual`, inspect `Distribution` | Updates summary tables & scatterplots dynamically | [doc SRC-017] |
| 4 | S-013 | Click `NMA` -> select Data Element & Intervention level -> inspect OR matrix, $I^2$, Forest Plots, `SUCRA` | Computes NMA across comparative `>=2`-arm studies (`R-023`) | [doc SRC-018] |

## Branches and errors
| At step | Condition | What happens | Evidence |
|---|---|---|---|
| 2 | `>=30` included studies or quantitative data only in text (not tables) | `Smart MA Extraction` unsupported (`R-018`, `B-002`) | [doc SRC-005] |
| 4 | Single-arm studies only | Excluded from `NMA` (comparative `>=2`-arm evidence required) | [doc SRC-018] |

## Diagram
```mermaid
flowchart LR
    CfgMA[S-009 Interventions + Data Elements] --> Extract[S-010 Manual or SMAE <30]
    Extract --> Quant[S-013 Random/Fixed Summary]
    Quant --> NMA[Explore NMA: OR / I2 / Forest / SUCRA]
```

## Not tested
- Exact zero-cell continuity correction and multi-arm variance handling in NMA (`Q-004`) (L4 observe-only).
