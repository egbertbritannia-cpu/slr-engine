# FL-002 SuperDeduper Confidence-Banded Deduplication
User goal: Eliminate duplicate bibliographic citations across search batches without losing unique studies. · Features: F-004, F-005, F-019 · Status: L4-doc-reconstructed

Happy path: ~5 clicks (`Run Deduplication` -> `Open Deduplication Mode` -> `Confirm All` on Very High/High/Medium -> review Low/Mixed) [doc SRC-001], [doc SRC-002].

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-005 | Click `Run Deduplication` | SuperDeduper normalizes metadata (`Title`, `DOI`, `Authors`, `Journal`, `Pages`, `Volume`, `Abstract`), blocks, scores pairs, and buckets clusters (`R-003`, `R-004`) | [doc SRC-001], [doc SRC-002] |
| 2 | S-006 | Click `Open Deduplication Mode` | Displays 4 confidence tabs (`Very High >=0.9`, `High >=0.7`, `Medium >=0.4`, `Low and Mixed >=0.01`) | [doc SRC-001], [doc SRC-002] |
| 3 | S-006 | Click `Confirm All` on top confidence tiers | Auto-confirms duplicates in those batches | [doc SRC-002] |
| 4 | S-006 | Inspect `Low and Mixed` clusters (or open Focus Mode) | Locks cluster to active user; shows `✔`/`✖` and green/orange diffs | [doc SRC-002] |
| 5 | S-006 | Click `Not a duplicate` (`X`) or `Mark as primary` or confirm | Splits false positive or swaps primary reference (`R-005`) | [doc SRC-002] |

## Branches and errors
| At step | Condition | What happens | Evidence |
|---|---|---|---|
| 4 | Another reviewer opens same cluster | Cluster is locked and blocked for concurrent users | [doc SRC-002] |
| 5 | Living review update: primary already in screening | `Mark as duplicate` is disabled for records already in screening | [doc SRC-002] |

## Diagram
```mermaid
flowchart LR
    Run[Run SuperDeduper] --> Buckets[4 Confidence Buckets]
    Buckets -->|Very High / High / Medium| AutoConfirm[Confirm All Batch]
    Buckets -->|Low and Mixed| Lock[Cluster Lock + Side-by-Side Diff]
    Lock -->|True Dup| KeepPrimary[Confirm Duplicate]
    Lock -->|False Positive| Split[Not a Duplicate]
```

## Not tested
- Exact execution time of SuperDeduper on 40,000+ records in live UI (L4 observe-only).
