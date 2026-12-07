# FL-004 External Full-Text PDF Retrieval, Batch Matching & Screening
User goal: Obtain PDFs externally, batch-upload and auto-match them to references, and perform AI-assisted full-text screening. · Features: F-011, F-012, F-013 · Status: L4-doc-reconstructed

Happy path: ~7 clicks (`Open PDF` / Article Galaxy -> batch upload -> auto-match -> Full-Text Focus Mode -> `Send decision`) [doc SRC-004], [doc SRC-008], [doc SRC-025].

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-009 | Click `Open PDF` (OpenAlex) or Article Galaxy link | Opens external retrieval tab/email outside Laser AI security boundary (`R-015`) | [doc SRC-008] |
| 2 | S-009 | Batch-upload downloaded PDFs | Auto-matcher parses `AuthorName-Year-Title.pdf` (`<=60` pages, text PDF) (`R-016`) | [doc SRC-025] |
| 3 | S-009 | Manually link unmatched PDFs or approve AI-generated orphan references | Completes reference-to-PDF attachments | [doc SRC-012], [doc SRC-025] |
| 4 | S-010 | Configure Full-Text Decision Logic & screen in Focus Mode | Decision Logic Executor evaluates PDFs in question order (early exclusion, no prioritization) | [doc SRC-004] |

## Branches and errors
| At step | Condition | What happens | Evidence |
|---|---|---|---|
| 2 | PDF > 60 pages or scanned image | Auto-matching skipped; manual matching required | [doc SRC-025] |
| 4 | Publisher license prohibits AI processing | User must screen manually without running AI executor (`BR-006`) | [doc SRC-009] |

## Diagram
```mermaid
flowchart LR
    Ext[External OpenAlex / Article Galaxy] --> Up[S-009 Batch PDF Upload]
    Up --> Match{Filename Author-Year-Title & <=60p?}
    Match -->|Yes| Link[Auto-Linked to Ref]
    Match -->|No| Manual[Manual Match Queue]
    Link --> FT[S-010 Full-Text Decision Logic]
    Manual --> FT
```

## Not tested
- Exact error message when uploading password-protected or corrupted PDFs (L4 observe-only).
