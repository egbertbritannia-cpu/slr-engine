# FL-005 Configure team blinding and export Analysis tables/plots
User goal: Configure team blinding and export Analysis tables/plots · Features: F-010, F-012, F-013 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-011 | Toggle `Blinding` and configure per-user visibility; assign studies via `S-005` | Isolates independent reviewer work | [doc SRC-011] |
| 2 | S-010 | Open `Analysis`, build sub-tables/plots, review PRISMA, click `Download` | Exports CSV/Excel & PRISMA outputs | [doc SRC-009], [doc SRC-014] |

## Diagram
```mermaid
flowchart LR
    S011[S-011 Blinding & Assign] --> S010[S-010 Tables, Plots, PRISMA & CSV/Excel]
```

## Not tested
- Exact click latencies, batch timeouts, and error recovery inside `app.silvi.ai` (`Q-001`, `Q-008`).
