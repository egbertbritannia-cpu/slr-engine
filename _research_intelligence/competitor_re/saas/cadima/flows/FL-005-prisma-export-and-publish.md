# FL-005 Generate PRISMA diagram, spreadsheets, and optional public record
User goal: Generate PRISMA diagram, spreadsheets, and optional public record · Features: F-011, F-012 · Status: draft

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-013 | Download PRISMA flow diagram | Exports `.docx` flow diagram | [doc SRC-006], [doc SRC-007] |
| 2 | S-013 | Download reference lists, screening/kappa logs, appraisal & extraction | Exports `.xlsx` and `.ris` files | [doc SRC-007] |
| 3 | S-013 | Optionally upload synthesis outputs and toggle public visibility | Publishes protocol/final review to `S-001` | [doc SRC-004], [doc SRC-007] |

## Diagram
```mermaid
flowchart LR
    S013a[S-013 Export PRISMA .docx + .xlsx + RIS] --> S013b[Optional Public Upload to S-001]
```

## Not tested
- Exact click counts and error recovery dialogs inside authenticated sessions (`Q-002`).
