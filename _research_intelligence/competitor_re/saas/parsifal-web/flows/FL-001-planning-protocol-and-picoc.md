# FL-001 Sign up and design PICOC protocol
User goal: Sign up and design PICOC protocol · Features: F-001, F-002, F-003 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-002 | Register & log in via username or email | Redirects to user reviews dashboard | [doc SRC-001], [doc SRC-007] |
| 2 | S-004 | Enter Objectives, RQs, PICOC, Keywords/Synonyms | Links keywords to PICOC facets | [doc SRC-004], [doc SRC-008] |
| 3 | S-004 | Build or generate Search String, add Sources & IC/EC | Saves protocol (warning: `Suggested search string` overwrites manual string `#132`) | [doc SRC-008], [doc SRC-009] |

## Diagram
```mermaid
flowchart LR
    S002[S-002 Login] --> S004a[S-004 PICOC & Keywords] --> S004b[S-004 Search String & IC/EC]
```

## Not tested
- Exact click counts and authenticated error messages (`Q-002`).
