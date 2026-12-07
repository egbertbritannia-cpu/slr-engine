# FL-006 Living Review Update, Flexible Analysis & Report Export
User goal: Append new search results to an active project, pivot extracted data, generate PRISMA, and export Word/PDF/CSV deliverables. · Features: F-019, F-020, F-021, F-022, F-023 · Status: L4-doc-reconstructed

Happy path: ~6 clicks (`Import new RIS` -> `SuperDeduper` -> `Results` -> `Flexible Extraction Analysis` -> `Report Export`) [doc SRC-002], [doc SRC-010], [doc SRC-011], [doc SRC-024].

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-005 / S-006 | Import incremental RIS batch & run SuperDeduper | Locks `Mark as duplicate` on already-screened primaries; queues only net-new records (`R-006`, `R-023`) | [doc SRC-002], [doc SRC-016] |
| 2 | S-013 | Open `PRISMA Flow Diagram`, input DB/other search totals, export SVG/JPG | Auto-recalculates duplicates and renders PRISMA flow (`R-024`) | [doc SRC-010] |
| 3 | S-013 | Open `Flexible Extraction Analysis`: group by `Study ID`/`Arm`/`Country`, freeze columns, filter & export CSV | Saves custom analysis view & exports structured CSV (`R-025`) | [doc SRC-024] |
| 4 | S-014 | Create report from template, cite project records, lock & edit sections, export Word/PDF | Auto-generates reference list and exports DOCX/PDF (`R-026`) | [doc SRC-011], [doc SRC-014] |

## Branches and errors
| At step | Condition | What happens | Evidence |
|---|---|---|---|
| 3 | Numeric filter applied to text-typed column | Numeric filters disabled until user toggles `A` -> `123` type icon | [doc SRC-024] |
| 4 | Two users open same report section | Section locked to active editor; second user blocked | [doc SRC-011] |

## Diagram
```mermaid
flowchart LR
    NewRIS[S-005 Append RIS Batch] --> Dedup[S-006 Dedup Protect Screened]
    Dedup --> ScreenExt[Screen & Extract New Only]
    ScreenExt --> PRISMA[S-013 PRISMA + Flexible Pivot]
    PRISMA --> Report[S-014 Locked Sections -> DOCX/PDF]
```

## Not tested
- Automated recurring API search scheduling vs manual RIS re-upload (`Q-005`) (L4 observe-only).
