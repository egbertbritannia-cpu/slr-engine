# FL-005 Export report/Excel and invite co-authors
User goal: Export report/Excel and invite co-authors · Features: F-011, F-012 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-011 | Export `.docx` report, Excel extraction `.xlsx`, or Articles `.xls` | Downloads report/spreadsheet | [doc SRC-007], [doc SRC-009] |
| 2 | S-012 | Open `Review Settings -> Manage Access`, invite by user/email/code | Grants co-author access (no limit on authors) | [doc SRC-001], [doc SRC-007] |

## Diagram
```mermaid
flowchart LR
    S011[S-011 .docx / .xlsx Export] --> S012[S-012 Manage Access & Transfer]
```

## Not tested
- Exact click counts and authenticated error messages (`Q-002`).
