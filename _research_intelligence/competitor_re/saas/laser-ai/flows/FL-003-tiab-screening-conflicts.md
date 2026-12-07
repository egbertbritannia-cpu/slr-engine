# FL-003 AI-Assisted TiAb Screening & Conflict Adjudication
User goal: Configure decision logic, distribute screening tasks, screen records with AI support, commit decisions, and resolve conflicts. · Features: F-006, F-007, F-008, F-009, F-010 · Status: L4-doc-reconstructed

Happy path: ~4 setup clicks + `A`/`1-9` per record + 2 clicks (`Send decision` -> resolve conflicts) [doc SRC-003], [doc SRC-017], [doc SRC-019], [doc SRC-020].

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-007 | Enter protocol criteria and generate/verify Decision Logic + exclusion reasons | Creates structured Yes/No/Unclear logic; enables `Screening Tasks` (`R-007`) | [doc SRC-003], [doc SRC-020] |
| 2 | S-007 | Distribute tasks (`Proportional`, `Individual`, or `Open pool`) & set conflict strategy | Assigns queues to reviewers (`C-007`) | [doc SRC-017], [doc SRC-020] |
| 3 | S-008 | Screen records in Focus Mode (`A` Include, `1-9` Exclude, `Postpone`) | Active learning auto-reranks remaining queue; Decision Logic Executor shows hints + highlights | [doc SRC-003], [doc SRC-019] |
| 4 | S-008 | Click `Send decision` | Publishes batch to manager, locks records from researcher edits, triggers conflict detection (`R-012`) | [doc SRC-019] |
| 5 | S-007 | Resolve `IN vs OUT` / `OUT vs OUT` conflicts | Applies automatic rule or routes to human adjudicators (`R-013`, `R-014`) | [doc SRC-017] |

## Branches and errors
| At step | Condition | What happens | Evidence |
|---|---|---|---|
| 2 | Double screening selected with only 1 project user | `Screening Tasks` button stays disabled | [doc SRC-020] |
| 4 | Researcher tries to edit after `Send decision` | Blocked; only Manager can alter via References panel | [doc SRC-019] |

## Diagram
```mermaid
flowchart LR
    Setup[S-007 Criteria + Decision Logic] --> Dist[C-007 Distribute Tasks]
    Dist --> Focus[S-008 Focus Mode A/1-9]
    Focus --> Send[Send Decision Lock]
    Send --> Conflict{Conflict?}
    Conflict -->|Yes| Resolve[S-007 Adjudicate IN/OUT or Hierarchy]
    Conflict -->|No| Next[S-009 Full-Text Stage]
```

## Not tested
- Exact conflict tie-breaking UX when multiple reviewers disagree on exclusion hierarchy (L4 observe-only).
