# FL-003 Retrieve full texts and extract grounded data with tags & AI
User goal: Retrieve full texts and extract grounded data with tags & AI · Features: F-007, F-008, F-009 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-007 | Click `Go to Full Text` | Auto-fetches OA PDFs; `S-012` plugin or `Browse files` handles paywalled PDFs | [doc SRC-003], [doc SRC-013], [doc SRC-014] |
| 2 | S-008 | Create `Text`/`Numeric`/`Category` tags with AI prompt `Description` | Defines structured extraction schema | [doc SRC-009], [doc SRC-010] |
| 3 | S-007 | Highlight PDF manually OR click `Let AI extract` -> click tag to jump to paragraph -> `Approve` | Anchors extracted data to verbatim PDF locations | [doc SRC-010] |

## Diagram
```mermaid
flowchart LR
    S007a[S-007 Full-Text PDFs] --> S008[S-008 Typed Tag Prompts] --> S007b[S-007 AI Extract -> Jump -> Approve]
```

## Not tested
- Exact click latencies, batch timeouts, and error recovery inside `app.silvi.ai` (`Q-001`, `Q-008`).
