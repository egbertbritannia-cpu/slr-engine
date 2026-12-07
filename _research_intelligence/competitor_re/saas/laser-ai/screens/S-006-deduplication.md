# S-006 SuperDeduper Confidence Batches & Focus Comparison Mode
Features: F-004, F-005, F-019 · URL: `/projects/:id/deduplication` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Displays SuperDeduper duplicate clusters grouped into four confidence tiers (`Very High`, `High`, `Medium`, `Low and Mixed`), provides batch `Confirm All` and side-by-side field diff comparison (`✔`/`✖` + green/orange word highlights), and enforces single-reviewer cluster locking [doc SRC-001], [doc SRC-002].

## Entry points
- `Open Deduplication Mode` after `Run Deduplication` finishes in `S-005`.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Confidence Bucket Tabs | `Very High (>=0.9)`, `High (>=0.7)`, `Medium (>=0.4)`, `Low and Mixed (>=0.01)` with record & entry totals | - | [doc SRC-001], [doc SRC-014] |
| 2 | Batch Toolbar | `Confirm All` batch approval button | - | [doc SRC-002] |
| 3 | Cluster List & Diff Panel | Primary record + duplicates, `✔`/`✖` field match badges, green/orange field/word diff highlights, `Not a duplicate` (`X`) | - | [doc SRC-002] |
| 4 | Deduplication Focus Mode | Side-by-side column alignment, `Mark as primary`, `Not a duplicate`, confirm/skip cluster | - | [doc SRC-002] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | Zero duplicates detected | Empty cluster queue | [doc SRC-002] |
| Typical | Multi-DB RIS import | Four confidence buckets with clustered records | [doc SRC-002] |
| Locked | Another reviewer opens cluster, or primary already in screening | Cluster blocked for concurrent users; `Mark as duplicate` disabled on screened primaries | [doc SRC-002] |

## Rules
- R-003, R-004, R-005, R-006 [doc SRC-001], [doc SRC-002], [doc SRC-014].

## Not tested
- Exact cluster lock timeout when a user closes browser tab mid-review (L4 observe-only).
