# FL-001 Create project, import via DB/RIS/Plugin, and deduplicate
User goal: Create project, import via DB/RIS/Plugin, and deduplicate · Features: F-002, F-003, F-004 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-003 | Click `Create new project`, enter title | Project created immediately (no Cochrane/protocol gate) | [doc SRC-003], [doc SRC-014] |
| 2 | S-004 | Paste PubMed query / OpenAlex URL / ERIC URL / RIS (or use `S-012` plugin) | Fetches studies & OA abstracts; auto-deduplicates | [doc SRC-004], [doc SRC-005], [doc SRC-006] |
| 3 | S-005 | Filter `Studies with duplicates` -> inspect badge -> `This is not a duplicate` if false positive | Unmerges or confirms manual merge | [doc SRC-006] |

## Diagram
```mermaid
flowchart LR
    S003[S-003 Create Project] --> S004[S-004 DB/RIS/Plugin Import] --> S005[S-005 Auto-Dedup Review]
```

## Not tested
- Exact click latencies, batch timeouts, and error recovery inside `app.silvi.ai` (`Q-001`, `Q-008`).
