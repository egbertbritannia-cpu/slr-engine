# S-005 Reference List & RIS Import Manager
Features: F-003, F-019 · URL: `/projects/:id/references` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Manages bibliographic reference ingestion via RIS/TXT batches, batch renaming/deletion prior to distribution, Boolean metadata filtering, single-reference edits, `Run Deduplication` trigger, and Living Review incremental imports [doc SRC-002], [doc SRC-016].

## Entry points
- `References` tab in `C-001` or `Upload` button in `S-004`.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Toolbar | `Import references` (RIS/TXT), `Run Deduplication`, `Open Deduplication Mode`, `Export references` | - | [doc SRC-002], [doc SRC-016] |
| 2 | Batch List | Uploaded batches with count, upload date, rename pen icon, and dot-menu delete | - | [doc SRC-016] |
| 3 | Reference Grid & Filter Drawer | Filterable/sortable reference table, Boolean search, individual manager overrides | C-002 | [doc SRC-019] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New project | Drag-and-drop RIS upload prompt | [doc SRC-016] |
| Typical | Batches uploaded | Batch list + reference table | [doc SRC-016] |
| Locked | After distributing references from a batch | Batch delete option disabled (`R-002`) | [doc SRC-016] |

## Rules
- R-001, R-002 (RIS-only import and post-distribution batch deletion lock) [doc SRC-016].

## Not tested
- Maximum RIS file size, character encoding edge cases, and upload progress indicator (L4 observe-only).
