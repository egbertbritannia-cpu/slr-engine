# FL-003 Screen with ARCTIC ranking, PICO highlights, hotkeys & triage
User goal: Screen with ARCTIC ranking, PICO highlights, hotkeys & triage · Features: F-006, F-007 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-007 | Pick batch size (`40`/`60`/`100`); `ARCTIC` orders `Likely Includes First` with PICO highlights | Auto-advances on `Y` (Yes), `M` (Maybe->adjudication), `X` (Exclude-Other) | [doc SRC-007], [doc SRC-009] |
| 2 | S-007 | Judicator resolves `Pending Conflicts` (optionally blinded to Reviewer names) | Sets final consensus; `Omit article` logs in 2 PRISMA slots | [doc SRC-006], [doc SRC-009] |
| 3 | S-008 | Optionally run `Full-Text Triage` to partition articles by study design | Groups subsequent Full-Text/RoB/Extraction into homogeneous batches | [doc SRC-009] |

## Diagram
```mermaid
flowchart LR
    S007a[S-007 ARCTIC Screen Y/M/X] --> S007b[Judicator Consensus] --> S008[S-008 Study-Type Triage]
```

## Not tested
- Exact click latencies, batch deduplication runtime (`PMC13732358`), and Support Ask AI turnaround (`Q-001`, `Q-005`).
