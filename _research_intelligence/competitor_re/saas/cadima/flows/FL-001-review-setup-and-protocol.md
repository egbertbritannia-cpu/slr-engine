# FL-001 Initialize review, invite team, and compile protocol
User goal: Initialize review, invite team, and compile protocol · Features: F-001, F-002, F-003 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-001 | Click `Login` / `Create account?` | Opens auth & Terms gate modal | [doc SRC-001] |
| 2 | S-002 | Register, accept `CADIMA_terms_and_conditions.pdf`, sign in | Redirects to Synthesis Database | [doc SRC-001], [doc SRC-005] |
| 3 | S-001 | Click `create new evidence synthesis` | Opens review setup (`S-003`) | [doc SRC-004] |
| 4 | S-003 | Enter title, choose SR/Map + PICO/PIT/PO, invite team | Creates review with user as `RC` | [doc SRC-007] |
| 5 | S-005 | Enter/upload protocol blocks (`.docx`/`.xlsx`/`.pdf`), mark blocks, compile | Generates single draft protocol document | [doc SRC-006], [doc SRC-007] |

## Diagram
```mermaid
flowchart LR
    S001[S-001 Landing] --> S002[S-002 Auth & Terms] --> S003[S-003 Setup & Team] --> S005[S-005 Protocol Compiler]
```

## Not tested
- Exact click counts and error recovery dialogs inside authenticated sessions (`Q-002`).
