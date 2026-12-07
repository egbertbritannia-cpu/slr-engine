# FL-004 Assess Risk of Bias with RoB2, AMSTAR2, or NOS
User goal: Assess Risk of Bias with RoB2, AMSTAR2, or NOS · Features: F-011 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-009 | Enable Critical Appraisal phase & pick `RoB2`, `AMSTAR2`, or `NOS` | Loads official domains & signaling questions | [doc SRC-012] |
| 2 | S-009 | Click 1-click AI suggestion -> inspect rationale & PDF highlight -> Approve/Adjust/Reject | Computes official overall RoB score | [doc SRC-012] |

## Diagram
```mermaid
flowchart LR
    S009a[S-009 Pick RoB2/AMSTAR2/NOS] --> S009b[S-009 AI Rationale + PDF Highlight -> Approve]
```

## Not tested
- Exact click latencies, batch timeouts, and error recovery inside `app.silvi.ai` (`Q-001`, `Q-008`).
