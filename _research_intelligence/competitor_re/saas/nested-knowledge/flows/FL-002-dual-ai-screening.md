# FL-002 Blind Dual / Robot / Smart Screening & Adjudication
User goal: Screen records independently (with optional AI 2nd reviewer or thresholding) and adjudicate disagreements with live $\kappa$. · Features: F-006, F-007, F-008, F-009, F-010 · Status: L4-doc-reconstructed

Happy path: ~5 setup clicks + 1 click/record + `Auto-adjudicate` [doc SRC-002], [doc SRC-003], [doc SRC-007], [doc SRC-014].

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-014 / S-007 | Enable `Dual` (or `Dual Two-Pass`) screening and configure criteria / exclusion reasons | Enables `Adjudicate Screening`; enables `Smart Config` (`C-002`) | [doc SRC-007], [doc SRC-001] |
| 2 | S-007 | Optionally run `Smart Screener` (`<=5k` abstracts / `<=1k` full texts) or enable `Robot Screener` (`>=50` adjudicated, `>=10` inclusions) | Populates Yes/No answers + annotations or fills 2nd reviewer seat (`R-010`, `R-011`, `R-012`) | [doc SRC-001], [doc SRC-002], [doc SRC-003] |
| 3 | S-008 | Human reviewers screen with `RoboPICO` highlights (`C-005`) and blinded peer upload status | Records decisions; queues records with 2 decisions for adjudication (`R-009`) | [doc SRC-007], [doc SRC-011] |
| 4 | S-008 / S-004 | Admin clicks `Auto-adjudicate` (`Any`/`Exact`/`Shared`), resolves conflicts, checks live $\kappa$ | Resolves agreements automatically and displays pairwise Cohen's $\kappa$ (`R-013`, `R-014`) | [doc SRC-007], [doc SRC-014] |

## Branches and errors
| At step | Condition | What happens | Evidence |
|---|---|---|---|
| 1 | Switch from Dual back to Standard/Two-Pass mid-review | All un-adjudicated individual reviewer decisions are discarded (`R-008`) | [doc SRC-007] |
| 2 | Use Thresholding in Single Screening | Bulk includes/excludes records meeting Yes-count threshold without manual review | [doc SRC-003] |

## Diagram
```mermaid
flowchart LR
    Cfg[S-007 Mode + Criteria] --> R1[Human Reviewer 1]
    Cfg --> R2[Human 2 / Robot / Smart Screener]
    R1 --> Adj[S-008 Adjudicate + Auto-Adjudicate]
    R2 --> Adj
    Adj --> Kappa[S-004 Live Kappa]
```

## Not tested
- Exact adjudication latency when auto-adjudicating 5,000+ studies (L4 observe-only).
