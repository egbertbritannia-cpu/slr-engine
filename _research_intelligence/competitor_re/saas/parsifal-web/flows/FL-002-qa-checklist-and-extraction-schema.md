# FL-002 Configure weighted QA checklist and typed extraction form
User goal: Configure weighted QA checklist and typed extraction form · Features: F-004, F-005 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-005 | Add QA questions, weighted answers (`1.0`/`0.5`/`0.0`), and cutoff score | Saves QA rubric | [doc SRC-005] |
| 2 | S-006 | Add typed Data Extraction fields (7 validated types) | Saves extraction schema | [doc SRC-006] |

## Diagram
```mermaid
flowchart LR
    S005[S-005 QA Checklist + Cutoff] --> S006[S-006 Typed Extraction Form]
```

## Not tested
- Exact click counts and authenticated error messages (`Q-002`).
