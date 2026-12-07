# FL-002 Upload 15-format batches and reconcile low-confidence duplicates
User goal: Upload 15-format batches and reconcile low-confidence duplicates · Features: F-004, F-005 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-005 | Drag-drop file (`PMID`/`.ris`/`.bib`/`.enw`/`.xml`/`.xlsx`) & pick Source Format | Queues batch, logs `Batch ID` & import errors | [doc SRC-008] |
| 2 | S-006 | `Merge Duplicates` auto-merges high-confidence dupes; low-confidence go to `Duplicates` | Reviewer inspects numbered tabs, clicks `Make Primary` or `Not a duplicate` | [doc SRC-008] |

## Diagram
```mermaid
flowchart LR
    S005[S-005 Upload Batch] --> S006a[Auto-Merge High Confidence] --> S006b[S-006 Resolve Pending Dupes]
```

## Not tested
- Exact click latencies, batch deduplication runtime (`PMC13732358`), and Support Ask AI turnaround (`Q-001`, `Q-005`).
