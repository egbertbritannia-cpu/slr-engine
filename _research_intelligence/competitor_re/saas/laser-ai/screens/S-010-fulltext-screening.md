# S-010 Full-Text Screening Dashboard & Focus Mode
Features: F-013 · URL: `/projects/:id/screening/fulltext` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Executes full-text eligibility screening with PDF attachment viewer (`C-005`), Full-Text Screening Decision Logic Generator & Executor (`C-004` — intentionally omitting TiAb Record Prioritization and Abstract Formatting), task distribution (`C-007`), and conflict resolution [doc SRC-004], [doc SRC-014].

## Entry points
- Sidebar `Full-text screening` tab (`C-001`) or dashboard card in `S-004`.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Left Sidebar Tabs | Reference list, Instructions, PDF Attachments list | C-003 | [doc SRC-004] |
| 2 | Center PDF Pane | Embedded full-text PDF viewer with highlighted evidence passages | C-005 | [doc SRC-004] |
| 3 | Right Decision Pane | Decision Logic Executor per-question hints, rationales, early-exclusion decision buttons | C-004 | [doc SRC-004] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Missing PDF | Record promoted from TiAb without PDF | Upload prompt / retrieval link (`S-009`) | [doc SRC-008] |
| Typical | PDF attached & AI logic active | Per-question hints with highlighted PDF passages | [doc SRC-004] |

## Rules
- R-017 (Full-text early-exclusion logic & omission of prioritization/abstract formatting) [doc SRC-004].

## Not tested
- Live PDF rendering performance for 40-60 page PDFs and full-text conflict UI (L4 observe-only).
