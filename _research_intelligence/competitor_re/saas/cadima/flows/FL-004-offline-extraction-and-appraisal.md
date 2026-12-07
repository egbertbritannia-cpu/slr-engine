# FL-004 Extract study data online/offline and run critical appraisal
User goal: Extract study data online/offline and run critical appraisal · Features: F-009, F-010 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-011 | Define critical appraisal criteria & judgement scale before extraction | Locks appraisal rubric | [doc SRC-006] |
| 2 | S-011 | Define extraction columns and mark appraisal-relevant columns | Auto-generates extraction sheet | [doc SRC-006], [doc SRC-007] |
| 3 | S-011 | Download `.xlsx`, extract offline, and re-upload `.xlsx` (or enter online) | Populates study extraction values | [doc SRC-006], [doc SRC-007] |
| 4 | S-012 | `RC` allocates studies; reviewers appraise with co-displayed metadata | Flags any coding inconsistencies for resolution | [doc SRC-006], [doc SRC-007] |

## Diagram
```mermaid
flowchart LR
    S011a[S-011 Define Appraisal & Sheet] --> S011b[Extract Online or .xlsx] --> S012[S-012 Critical Appraisal]
```

## Not tested
- Exact click counts and error recovery dialogs inside authenticated sessions (`Q-002`).
