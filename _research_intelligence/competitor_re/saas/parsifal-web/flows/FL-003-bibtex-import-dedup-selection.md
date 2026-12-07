# FL-003 Import BibTeX per source, deduplicate, and select studies
User goal: Import BibTeX per source, deduplicate, and select studies · Features: F-006, F-007, F-008 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-007 | Upload `.bib` or paste raw BibTeX per Source | Imports articles with DOI/URL/Keywords | [doc SRC-007] |
| 2 | S-008 | Run duplicate detection across sources | Marks duplicates | [doc SRC-002] |
| 3 | S-008 | Filter `Unclassified` and Accept/Reject with criterion | Updates shared article status | [doc SRC-007], [doc SRC-010] |

## Diagram
```mermaid
flowchart LR
    S007[S-007 BibTeX Import] --> S008a[S-008 Dedup] --> S008b[S-008 Study Selection]
```

## Not tested
- Exact click counts and authenticated error messages (`Q-002`).
