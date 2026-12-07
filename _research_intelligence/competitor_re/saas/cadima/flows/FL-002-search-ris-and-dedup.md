# FL-002 Log searches, upload RIS batches, and deduplicate
User goal: Log searches, upload RIS batches, and deduplicate · Features: F-004, F-005 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-006 | Create search string tied to database source | Saves search log entry | [doc SRC-002], [doc SRC-007] |
| 2 | S-006 | Upload `.txt` file in RefMan (RIS) format | Imports citations, flags missing abstracts | [doc SRC-002], [doc SRC-006] |
| 3 | S-006 | Tick `select` checkbox in front of search entries | Includes search batch in merged pool | [doc SRC-002] |
| 4 | S-006 | Run duplicate identification script | Flags potential duplicates | [doc SRC-002], [doc SRC-006] |
| 5 | S-007 | Open `merged reference list` and resolve duplicates | Produces clean reference list without losing existing ratings | [doc SRC-002] |

## Diagram
```mermaid
flowchart LR
    S006a[S-006 Add Search + RIS] --> S006b[Tick select + Run Dedup] --> S007[S-007 Merged Reference List]
```

## Not tested
- Exact click counts and error recovery dialogs inside authenticated sessions (`Q-002`).
