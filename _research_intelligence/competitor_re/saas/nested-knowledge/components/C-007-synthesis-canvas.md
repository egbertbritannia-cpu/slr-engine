# C-007 Interactive Synthesis Visualization Canvas
Product name: Synthesis Canvas · Used in: S-013 · Status: L4-doc-reconstructed

## Anatomy
| # | Part | Content | Evidence |
|---|---|---|---|
| 1 | Qualitative Views | `Sunburst` (`Filter` vs `Zoom` inner-ring drilldown) & `Dendrogram` toggle (not embeddable) | [doc SRC-016] |
| 2 | Quantitative Views | `Summary` (`Random`/`Fixed` effects, `Table`/`Visual`), `Distribution` scatterplot, `NMA` (OR matrix, $I^2$, Forest Plot, SUCRA, Funnel) | [doc SRC-017], [doc SRC-018] |

## States
| State | Visual change | Evidence |
|---|---|---|
| Multi-segment Filter | Clicking multiple Sunburst segments stacks AND filters | [doc SRC-016] |

## Not tested
- Touch/mobile gestures on Sunburst Zoom and iframe embed CSP headers (L4 observe-only).
