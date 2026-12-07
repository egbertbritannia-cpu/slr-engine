# FL-004 Configure Domain/Set/Tab forms, trigger Ask AI, and extract/appraise
User goal: Configure Domain/Set/Tab forms, trigger Ask AI, and extract/appraise · Features: F-008, F-009, F-010 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-009 | Upload Excel template or build `Domains` + repeating `Sets`/`Tabs` + `Enable AI Query` | Generates form & AI prompts | [doc SRC-010] |
| 2 | S-010 | Contact Support with Project Number to execute `Ask AI` batch (`B-002`) | Populates AI answers for human review | [doc SRC-010] |
| 3 | S-010 | Review PDF on left, autosave answers on right (green check), click `Completed` | Routes to QC/Judicator if Dual mode | [doc SRC-010] |

## Diagram
```mermaid
flowchart LR
    S009[S-009 Domains/Sets/Tabs] --> Support[Contact Support for Ask AI] --> S010[S-010 Split PDF Autosave + Judicate]
```

## Not tested
- Exact click latencies, batch deduplication runtime (`PMC13732358`), and Support Ask AI turnaround (`Q-001`, `Q-005`).
