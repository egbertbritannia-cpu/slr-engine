# FL-004 Extraction, RoB Consensus & PRISMA/RevMan Export
User goal: Extract study data, resolve consensus, and export datasets · Features: F-010, F-011, F-012, F-013, F-014 · Status: documented-L4

## Steps

| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-006 | Merge multiple papers of same trial into one Study | Links multiple `E-003` references under `E-004` Study | [doc SRC-006] |
| 2 | S-006 | Build/publish Extraction 1 or Extraction 2 + QA template | Unlocks extraction forms & AI PDF quote suggestions | [doc SRC-011] |
| 3 | S-006 | Two reviewers extract & click `Send for Consensus` | Routes to side-by-side Consensus grid (`C-003`) | [doc SRC-014] |
| 4 | S-007 | Export CSV/Excel, RevMan bundle, IRR & PRISMA diagram | Generates async download bundle | [doc SRC-015] |

## Branches and errors

| At step | Condition | What happens | Evidence |
|---|---|---|---|
| 3 | Extraction 2 used | Export to RevMan Web is unsupported; CSV only | [doc SRC-015] |

## Diagram

```mermaid
flowchart LR
    A[Merge Study] --> B[Dual Extraction + AI Suggestions]
    B --> C[Consensus Grid]
    C --> D[PRISMA + CSV/RevMan Export]
```

## Not tested
- Exact click latency, retry UX, and live browser network calls inside `app.covidence.org` (L4 observe-only).
