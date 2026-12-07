# FL-001 Create project, assign 8-role team, and configure per-stage workflows
User goal: Create project, assign 8-role team, and configure per-stage workflows · Features: F-002, F-003, F-013 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-003 | Click `Create Project`, enter Project Name, Description, Search Criteria | Initializes project (Description/Criteria aid AI priority screening) | [doc SRC-005] |
| 2 | S-004 | Set independent workflows for Abstract, Full-Text, RoB, Extraction (`Single`, `Dual`, `Principal`, `Calibration`) | Configures blinding & adjudication routing | [doc SRC-005], [doc SRC-010] |
| 3 | S-004 | Invite members with minimum required roles (`Reviewer`, `Judicator`, `Librarian`, `Viewer`) | Sends invites and scopes dashboards | [doc SRC-007] |

## Diagram
```mermaid
flowchart LR
    S003[S-003 Create Project] --> S004a[S-004 Per-Stage Workflows] --> S004b[S-004 Invite 8-Role Team]
```

## Not tested
- Exact click latencies, batch deduplication runtime (`PMC13732358`), and Support Ask AI turnaround (`Q-001`, `Q-005`).
