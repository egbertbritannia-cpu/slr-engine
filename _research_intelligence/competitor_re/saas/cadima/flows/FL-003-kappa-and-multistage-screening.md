# FL-003 Calibrate criteria with kappa and screen across T/Ab/FT
User goal: Calibrate criteria with kappa and screen across T/Ab/FT · Features: F-006, F-007, F-008 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-008 | Enter selection criteria and assign team to kappa test | Samples random records for pilot rating | [doc SRC-007] |
| 2 | S-008 | Rate pilot sample and inspect Cohen's $\kappa$ | `RC` sets criteria list as `final` | [doc SRC-006], [doc SRC-007] |
| 3 | S-009 | `RC` allocates Title/Abstract/Full-Text records & mode | Team screens co-displayed title/abstract/PDF | [doc SRC-006], [doc SRC-007] |
| 4 | S-009 | Reviewers resolve flagged inconsistencies | Finalized eligible papers | [doc SRC-006] |
| 5 | S-010 | Run `Select studies from papers` | Splits eligible articles into 1:N studies for extraction | [doc SRC-002], [doc SRC-006] |

## Diagram
```mermaid
flowchart LR
    S008[S-008 Criteria & Kappa] --> S009[S-009 T/Ab/FT Screening] --> S010[S-010 Select Studies]
```

## Not tested
- Exact click counts and error recovery dialogs inside authenticated sessions (`Q-002`).
