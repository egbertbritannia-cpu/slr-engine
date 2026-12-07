# FL-001 Living Literature Search, Bibliomine & Duplicate Review
User goal: Execute/schedule automated database searches, mine landmark review PDFs, and audit auto-removed duplicates. · Features: F-001, F-002, F-003, F-004, F-005 · Status: L4-doc-reconstructed

Happy path: ~6 clicks (`Literature Search` -> `Add Search` -> select engine + query + schedule -> `Add` -> `Duplicate Review` -> `Download Queue`) [doc SRC-006], [doc SRC-009], [doc SRC-011].

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-005 | Click `Add Search`, optionally run `Smart Search` (`C-002`), select engine (`PubMed`/`EuropePMC`/`CT.gov`/`DOAJ`/`MAUDE`/`OpenAlex`/`Embase`) | Offers PubMed/Embase MeSH query translation; locks query/engine/date once added (`R-002`) | [doc SRC-009], [doc SRC-010] |
| 2 | S-005 | Set recurring schedule (e.g., monthly) or upload RIS / `Bibliomine` PDF | Imports records; `Bibliomine` runs Cermine + PubMed/CrossRef enrichment (`R-004`) | [doc SRC-009], [doc SRC-011] |
| 3 | S-006 | Open `Duplicate Review` and click `Download Queue` | Exports full audit spreadsheet before any queue clearing (`R-005`) | [doc SRC-006] |
| 4 | S-006 | Inspect red diffs, `Fill Fields` merge, or `Keep Both Records Separately` | Restores false positives or permanently confirms deletions via `Clear Queue` (`R-006`) | [doc SRC-006] |

## Branches and errors
| At step | Condition | What happens | Evidence |
|---|---|---|---|
| 1 | Embase selected without org API Key + Institutional Token | Embase unavailable until org admin configures Elsevier credentials (`R-003`) | [doc SRC-010] |
| 4 | User clicks `Clear Queue` before `Download Queue` | Removed duplicate list is permanently purged and unrecoverable | [doc SRC-006] |

## Diagram
```mermaid
flowchart LR
    S005[S-005 Add Search / Bibliomine] --> Dedup[Auto-Deduplicate]
    Dedup --> S006[S-006 Duplicate Review]
    S006 --> DL[Download Queue CSV]
    DL --> Resolve[Keep Both / Fill Fields / Clear Queue]
```

## Not tested
- Recurring search conflict handling when two scheduled searches overlap (L4 observe-only).
