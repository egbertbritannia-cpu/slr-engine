# FL-001 Project Setup & RIS Batch Import
User goal: Create a review project, optionally reuse org templates, and ingest bibliographic search batches. · Features: F-001, F-002, F-003 · Status: L4-doc-reconstructed

Happy path: ~6 clicks (`Create new project` -> configure -> `References` -> `Import references` -> select `.ris`/`.txt` -> confirm) [doc SRC-016], [doc SRC-026].

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-002 | Click `Create new project` and enter metadata / team roles | Creates project and opens `S-004` Project Dashboard | [doc SRC-026] |
| 2 | S-005 | Open `References` -> click `Import references` (or drag-drop in `S-004`) | Accepts `.ris` or `.txt` (RIS-formatted) file | [doc SRC-016] |
| 3 | S-005 | Confirm upload | Creates named batch with record count and timestamp | [doc SRC-016] |
| 4 | S-005 | Optionally rename batch (pen icon) or delete batch before distribution | Updates batch or deletes records; delete locks once distributed (`R-002`) | [doc SRC-016] |

## Branches and errors
| At step | Condition | What happens | Evidence |
|---|---|---|---|
| 2 | Non-RIS file uploaded (e.g., `.bib`, `.csv`) | Rejected; only RIS or TXT containing RIS data accepted | [doc SRC-016] |
| 4 | Batch records already distributed to screening | Batch removal disabled; only individual references can be removed | [doc SRC-016] |

## Diagram
```mermaid
flowchart LR
    S002[S-002 Projects] --> S004[S-004 Dashboard]
    S004 --> S005[S-005 Import RIS Batch]
    S005 -->|Pre-distribution| EditDel[Rename or Delete Batch]
    S005 -->|Ready| FL002[FL-002 Deduplicate]
```

## Not tested
- Exact error banner copy on malformed RIS tags and max upload size (L4 observe-only).
