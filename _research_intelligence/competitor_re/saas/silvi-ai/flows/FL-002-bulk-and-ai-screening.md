# FL-002 Screen titles/abstracts manually, in bulk, and with AI suggestions
User goal: Screen titles/abstracts manually, in bulk, and with AI suggestions · Features: F-005, F-006 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-005 | Include `>=1` study and Exclude `>=1` study with exclusion criterion | Seeds minimal AI requirement | [doc SRC-008], [doc SRC-014] |
| 2 | S-006 | Enter project description + per-criterion prompt -> click `Screen studies` | AI classifies all remaining studies | [doc SRC-008] |
| 3 | S-005 | Owner filters `Suggestions -> Exclude -> [criterion]`, multi-selects (`Shift+Down`), removes exceptions (`X`), clicks `Use AI decisions` | Bulk applies human-approved exclusions | [doc SRC-008], [doc SRC-015] |

## Diagram
```mermaid
flowchart LR
    S005a[S-005 Seed 1 Inc + 1 Exc] --> S006[S-006 Criteria Prompts + Screen] --> S005b[S-005 Owner Filter + Bulk Apply]
```

## Not tested
- Exact click latencies, batch timeouts, and error recovery inside `app.silvi.ai` (`Q-001`, `Q-008`).
