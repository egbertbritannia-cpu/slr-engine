# FL-005 Critical Appraisal & Smart Critical Appraisal (SCA)
User goal: Appraise included studies against standard risk-of-bias checklists and publish Stoplight visuals. · Features: F-014, F-015 · Status: L4-doc-reconstructed

Happy path: ~5 clicks (`Nest Settings` -> select checklists & scope -> `Critical Appraisal` -> run SCA / appraise -> `Synthesis` Stoplight) [doc SRC-013], [doc SRC-020].

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-014 | Enable one or more checklists (`RoB 2`, `ROBINS-I`, `JBI`, `SIGN`, `NOS`, `QUADAS-2`, etc.), `Single`/`Dual` mode, and `Entire Study` vs `Outcome` scope | Populates checklist tabs on `S-011` (`R-019`) | [doc SRC-013] |
| 2 | S-011 | Optionally run `Smart Critical Appraisal (SCA)` on included studies with full-text PDFs | Generates checklist answers + annotations without overwriting human judgments (`R-020`) | [doc SRC-020] |
| 3 | S-011 | Review/edit judgments with autosave and rationale comments | Updates live Stoplight traffic-light charts in `S-013` | [doc SRC-013] |

## Branches and errors
| At step | Condition | What happens | Evidence |
|---|---|---|---|
| 1 | Outcome scope selected before MA Data Elements configured | Only `Entire Study` scope available until outcomes exist | [doc SRC-013] |
| 2 | Study lacks uploaded full-text PDF | SCA skips record (full text required) | [doc SRC-020] |

## Diagram
```mermaid
flowchart LR
    Set[S-014 Select Checklists + Scope] --> Appraise[S-011 SCA + Human Review]
    Appraise --> Stoplight[S-013 Stoplight Traffic-Light Visual]
```

## Not tested
- Dual appraisal conflict reconciliation screen layout (L4 observe-only).
