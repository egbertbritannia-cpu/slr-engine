# FL-004 Score quality assessment and extract data
User goal: Score quality assessment and extract data · Features: F-009, F-010 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-009 | Answer QA checklist per accepted study | Computes score; disconsiders studies below cutoff | [doc SRC-005] |
| 2 | S-010 | Fill typed extraction fields for QA-passing studies & mark Done | Validates types; saves extraction rows | [doc SRC-006], [doc SRC-009] |

## Diagram
```mermaid
flowchart LR
    S009[S-009 QA Scoring >= Cutoff] --> S010[S-010 Typed Data Extraction]
```

## Not tested
- Exact click counts and authenticated error messages (`Q-002`).
