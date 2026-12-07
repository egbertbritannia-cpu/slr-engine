# FL-002 Dual-Blind Title/Abstract Screening & Conflict Resolution
User goal: Screen references independently and adjudicate disagreements · Features: F-004, F-005, F-006, F-007, F-009 · Status: documented-L4

## Steps

| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-003 | Enable `Most relevant` sort & PICOS highlights | Reorders queue after >=25 votes (>=2 inc, >=2 exc) | [doc SRC-008] |
| 2 | S-003 | Reviewers A & B independently vote `Yes`, `No`, or `Maybe` | Votes stay hidden from co-reviewers until quorum reached | [doc SRC-003] |
| 3 | S-005 | Third/senior reviewer opens Resolve Conflicts | Displays conflicting votes (`Yes`/`No`/`Maybe`) for tie-break | [doc SRC-003] |

## Branches and errors

| At step | Condition | What happens | Evidence |
|---|---|---|---|
| 2 | Both vote `Maybe` | Moves directly to Full-Text Review (`S-004`) | [doc SRC-003] |
| 2 | One votes `Yes`/`No` and one `Maybe` | Treated as a conflict in `S-005` | [doc SRC-003] |

## Diagram

```mermaid
flowchart LR
    A[Unscreened Queue] --> B[Blind Vote A & B]
    B -->|Agree Yes / Both Maybe| C[Full-Text Review]
    B -->|Disagree| D[Resolve Conflicts]
    D --> C
```

## Not tested
- Exact click latency, retry UX, and live browser network calls inside `app.covidence.org` (L4 observe-only).
