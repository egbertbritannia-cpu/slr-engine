# S-005 Literature Search & Scheduled Automatic Searches
Features: F-001, F-002, F-003, F-004, F-007 · URL: `/nests/:id/search` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Runs and schedules recurring API searches (`PubMed`, `EuropePMC`, `ClinicalTrials.gov`, `DOAJ`, `MAUDE`, `OpenAlex`, org `Embase`), performs `Smart Search` & `Search Exploration` (`RoboPICO` terms), imports RIS/CSV/PMID/DOI/full-text files, and runs `Bibliomine` PDF reference mining [doc SRC-001], [doc SRC-009], [doc SRC-010], [doc SRC-011].

## Entry points
- Nest sidebar `Literature Search`.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Search List | Executed/scheduled searches with `Results: ####` link to Study Inspector & `More` details | - | [doc SRC-009] |
| 2 | Add Automatic Search Modal | Search Engine dropdown, Boolean Query box, MeSH Query Translation suggestion, Date Filter, Recurring Schedule, Notes | C-002 | [doc SRC-009] |
| 3 | File Import & Bibliomine | RIS/file import (`Cochrane`, `Scopus`, `WoS`, etc.), `Bibliomine` PDF uploader | - | [doc SRC-011], [doc SRC-027] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Post-Creation | After clicking `Add` on a search | Query, Search Engine, and Date become read-only; only Schedule editable | [doc SRC-009] |
| Recurring Update | Scheduled cron triggers | Auto-imports new records, deduplicates, emails Owner/Admins if enabled | [doc SRC-009] |

## Rules
- R-001, R-002, R-003, R-004 [doc SRC-009], [doc SRC-010], [doc SRC-011].

## Not tested
- Exact recurring frequency options (daily/weekly/monthly) and API pagination cap per search (L4 observe-only).
