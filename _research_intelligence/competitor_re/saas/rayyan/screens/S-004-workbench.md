# S-004 Screening Workbench (Web & Mobile)

Core three-pane screening workspace featuring left-hand facet filters, central sortable article table with ML relevance stars, and bottom/right abstract detail pane (`[doc SRC-001]`, `[doc SRC-005]`, `[doc SRC-009]`).

## Visible Controls
- 15+ left-sidebar workbench facets (Inclusion decisions, Exclusion reasons, User labels, Keywords for Include/Exclude, Topics, Languages, Publication Types, Authors, Journals, Years, Full-text types, Stages) `[doc SRC-001]`, `[doc SRC-005]`
- Blind Mode toggle (`is_blind`) in review header `[doc SRC-005]`
- Include (`1`) / Maybe (`0`) / Exclude (`-1`) buttons with mandatory/optional `__EXR__` exclusion reasons and custom labels (`C-002`) `[doc SRC-005]`
- Programmable keyboard shortcuts and multi-select bulk decision bar (Essential+) `[doc SRC-001]`, `[doc SRC-005]`
- "Compute ratings" button (`POST /calculate_ratings`) generating 1-5 relevance predictions (`C-003`) `[doc SRC-005]`
- Custom Inclusion/Exclusion keyword highlight manager (`POST /highlights`, `DELETE /highlight`) `[doc SRC-005]`, `[doc SRC-009]`

## Uses Components
- `C-001`, `C-002`, `C-003`

## Not tested
- Mobile iOS/Android offline sync conflict resolution and exact default keyboard bindings (`Q-001`).
