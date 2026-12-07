# FL-001 Import & Automated Deduplication
User goal: Import multi-database searches and isolate duplicates · Features: F-002, F-003, F-015 · Status: documented-L4

## Steps

| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-002 | Upload RIS / CSV / PubMed XML / EndNote XML file | Creates `E-002` ImportBatch; parses records and runs deduplication | [doc SRC-005] |
| 2 | S-002 | Review System-Detected Duplicates & Import History | Quarantines matched duplicates; logs counts in PRISMA | [doc SRC-004] |
| 3 | S-002 | Optionally tag import as Snowballed or undo erroneous import | Separates snowballed studies in PRISMA or reverts batch | [doc SRC-007] |

## Branches and errors

| At step | Condition | What happens | Evidence |
|---|---|---|---|
| 1 | Missing abstracts in RIS/CSV | User must re-export with abstracts or use DOI lookup | [doc SRC-005] |
| 2 | Trial limit >500 records | Upload blocked unless upgraded from Free Trial | [doc SRC-001] |

## Diagram

```mermaid
flowchart LR
    A[Upload RIS/XML] --> B[Parse & Auto-Dedup]
    B --> C[Import History + PRISMA]
    B --> D[Duplicate Quarantine]
```

## Not tested
- Exact click latency, retry UX, and live browser network calls inside `app.covidence.org` (L4 observe-only).
