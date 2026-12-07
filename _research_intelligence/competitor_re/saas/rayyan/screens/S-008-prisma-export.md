# S-008 PRISMA Diagram & Export Modal

Reporting screen for viewing automated PRISMA counts (Essential+) and exporting article metadata, decisions, labels, exclusion reasons, notes, and extraction answers (`[doc SRC-001]`, `[doc SRC-005]`).

## Visible Controls
- Automated PRISMA flow diagram generator (Essential+ paywall) `[doc SRC-001]`
- Format selector: `csv`, `ris`, `bib`, `enw` (`GET /reviews/{id}/export.{ext}`) `[doc SRC-005]`
- Granular `ExportFilters` checkboxes: `author_format` (`lf`/`fl`), `include_abstracts`, `include_decisions`, `all_decisions`, `include_labels`, `all_labels`, `include_exclusion_reasons`, `include_exclusion_reasons_col`, `include_user_notes`, `all_notes`, `include_fulltexts`, `include_questions`, `include_fields[]` `[doc SRC-005]`

## Uses Components
- `C-001`

## Not tested
- Exact image/SVG download formats of the Essential+ PRISMA diagram (`Q-001`).
