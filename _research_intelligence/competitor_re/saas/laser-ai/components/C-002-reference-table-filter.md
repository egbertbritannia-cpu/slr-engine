# C-002 Bibliographic Reference Table & Boolean Filter Drawer
Product name: Reference list panel · Used in: S-005, S-007, S-010 · Status: L4-doc-reconstructed

## Anatomy
| # | Part | Content | Evidence |
|---|---|---|---|
| 1 | Left Filter Drawer | Boolean query filter, AI suggestion filter, Decision logic per-question filter, stage/year filters | [doc SRC-019] |
| 2 | Reference Grid | Sortable rows, batch selection checkboxes, `Apply Ranking` button, inline `In/Out/Postpone` & `Clear decisions` | [doc SRC-019] |

## States
| State | Visual change | Evidence |
|---|---|---|
| Manual Ranking | Displays `Apply Ranking` button to reorder list by active learning score | [doc SRC-019] |

## Not tested
- Virtualization limit for 50,000+ rows and multi-column sort shortcuts (L4 observe-only).
