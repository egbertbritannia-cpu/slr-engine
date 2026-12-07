# C-006 Boolean Tag & Workflow Filter Builder
Product name: Study Inspector / Synthesis Filters · Used in: S-012, S-013 · Status: L4-doc-reconstructed

## Anatomy
| # | Part | Content | Evidence |
|---|---|---|---|
| 1 | Filter Chips | Predictive dropdown for bibliographic IDs, workflow statuses, inclusion probability, comments, and Boolean tag queries | [doc SRC-019], [doc SRC-027] |
| 2 | Negation Toggle | Circle icon toggles red `-` negation on any filter criterion | [doc SRC-019] |

## States
| State | Visual change | Evidence |
|---|---|---|
| Simple vs Advanced | Simplified layers AND conditions; Advanced supports OR/Boolean combinations | [doc SRC-019] |

## Not tested
- Query execution latency on 20,000+ study nests (L4 observe-only).
