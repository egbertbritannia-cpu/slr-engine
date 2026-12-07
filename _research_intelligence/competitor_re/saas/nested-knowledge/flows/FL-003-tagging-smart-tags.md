# FL-003 Ontological Tagging & Adaptive Smart Tags
User goal: Configure a hierarchical tag tree and extract qualitative study characteristics with human verification or rapid auto-apply. · Features: F-011, F-012 · Status: L4-doc-reconstructed

Happy path: ~6 clicks (`Configure Tagging` -> `Core` / `Adaptive` -> select `Recommend` -> review annotations in `Tagging`) [doc SRC-004], [doc SRC-024].

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-009 | Build hierarchical Tag Tree (`C-004`) or run `Smart Config` / `Core` (`PICOs`, `Type`, `Location`, `Size`) | Creates Form-based / Standard tag hierarchy (`R-015`) | [doc SRC-024], [doc SRC-027] |
| 2 | S-009 | Launch `Adaptive Smart Tags` (Enterprise): select scope (`Abstracts`/`Full Texts`/`Supplements`), `Annotations required`, optional `High Fidelity Mode`, and `Recommend` vs `Apply` | Queues background OpenAI extraction (`1-5+ min/study`; caps `250k`/`50k` questions) (`R-016`, `R-017`) | [doc SRC-004] |
| 3 | S-010 | Inspect suggested tags & source annotations in `Tagging` and accept/override | Applies verified tags to studies, updating `Synthesis` Sunburst in real time | [doc SRC-004], [doc SRC-016] |

## Branches and errors
| At step | Condition | What happens | Evidence |
|---|---|---|---|
| 2 | `Apply` mode selected | Skips human Tagging review and writes directly to outputs | [doc SRC-004] |
| 2 | Org `Usage Rights` blocks journal ISSN | AI extraction blocked for restricted records (`R-026`) | [doc SRC-023] |

## Diagram
```mermaid
flowchart LR
    Tree[S-009 Tag Tree + Smart Config] --> RunAI[Core / Adaptive Smart Tags]
    RunAI -->|Recommend| Review[S-010 Human Review + Annotations]
    RunAI -->|Apply| Synth[S-013 Live Sunburst]
    Review --> Synth
```

## Not tested
- Behavior when switching `Recommend` to `Apply` on already-tagged studies (L4 observe-only).
