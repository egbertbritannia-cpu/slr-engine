# FL-005 Generate PRISMA 2020, Study Selection AI, Snowball & Excel exports
User goal: Generate PRISMA 2020, Study Selection AI, Snowball & Excel exports · Features: F-011, F-012 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-011 | Open `Reports > PRISMA 2020 (Beta)` -> Download PNG/JPEG/PDF or `PRISMA2020` CSV + copy `Study Selection AI` | Produces PRISMA diagram & manuscript text | [doc SRC-011] |
| 2 | S-012 | Request `Citations`, `Tagged Citations`, `RoB`/`Extraction` (All vs Adjudicated), `Snowball Report` | Dispatches via email and `Export Dashboard` | [doc SRC-011] |

## Diagram
```mermaid
flowchart LR
    S011[S-011 PRISMA 2020 + AI Text] --> S012[S-012 Snowball & Export Dashboard]
```

## Not tested
- Exact click latencies, batch deduplication runtime (`PMC13732358`), and Support Ask AI turnaround (`Q-001`, `Q-005`).
