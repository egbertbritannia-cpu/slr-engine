# S-006: Data Extraction Matrix & Quote Drawer

- **Route**: `/reviews/{id}/extract` `[doc SRC-004]` `[inf] Q-005`
- **Purpose**: Define structured extraction columns (up to `5`/`20`/`30`/`40` by tier), run automated cell extraction across text, tables, and figures (`Scale+`), and inspect sentence-level source quotes `[doc SRC-002]` `[doc SRC-004]` `[doc SRC-008]`.
- **Features**: `F-009`, `F-010`, `F-011`, `F-016`, `F-021`
- **Components**: `C-001`, `C-003`, `C-004`, `C-007`, `C-008`
- **Key Elements**:
  - Column schema editor with AI-suggested columns, custom prompts, and tier cap enforcement (`Q-005`) `[doc SRC-002]` `[doc SRC-004]`.
  - Virtualized extraction matrix (`C-003`) with click-to-open verbatim quote drawer (`C-004`) displaying source sentences and PDF links `[doc SRC-008]` `[doc SRC-030]`.
  - Stage export (`ReviewData.stages.extract.csv` / `.xlsx`) `[doc SRC-003]` `[doc SRC-016]`.
- **Flows**: `FL-003`
- **Rules**: `R-013`, `R-014`, `R-015`, `R-025`

## Not tested
Scale-tier figure/table extraction UI fidelity and column-limit upgrade modal behavior (`Q-005`) were not observed directly.
