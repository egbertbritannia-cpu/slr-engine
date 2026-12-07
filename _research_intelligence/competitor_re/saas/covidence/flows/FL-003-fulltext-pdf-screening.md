# FL-003 Full-Text PDF Acquisition & Eligibility Screening
User goal: Attach PDFs and record mandatory PRISMA exclusion reasons · Features: F-008 · Status: documented-L4

## Steps

| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-004 | Trigger OA auto-upload or bulk upload PDFs (Zotero/EndNote) | Matches PDFs to references by title/DOI | [doc SRC-005] |
| 2 | S-004 | Reviewers inspect PDF and vote `Include` or `Exclude` | `Exclude` requires selecting a structured exclusion reason | [doc SRC-003] |

## Branches and errors

| At step | Condition | What happens | Evidence |
|---|---|---|---|
| 1 | Scanned/DRM/missing PDF | Manual single-PDF upload required | [doc SRC-005] |

## Diagram

```mermaid
flowchart LR
    A[Full-Text Queue] --> B[Attach PDFs]
    B --> C[Dual Full-Text Vote]
    C -->|Exclude + Reason| D[Excluded PRISMA]
    C -->|Include| E[Extraction]
```

## Not tested
- Exact click latency, retry UX, and live browser network calls inside `app.covidence.org` (L4 observe-only).
