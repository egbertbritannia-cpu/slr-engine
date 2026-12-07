# S-012 Data Extraction Workspace & QA Review
Features: F-016, F-017, F-018 · URL: `/projects/:id/extraction/work` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Side-by-side PDF and relational extraction workspace where reviewers inspect AI text/table extraction suggestions, click suggestions to flash/underline the exact PDF passage, map table rows/columns to DEF fields, resolve controlled vocabulary values, run QA validation, and monitor field-level *AI suggestion acceptance rate* [doc SRC-005], [doc SRC-006], [doc SRC-013], [doc SRC-014].

## Entry points
- Data Extraction dashboard (`My Tasks` or QA queue).

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Left PDF Viewer | Full-text PDF with underlined/flashing highlights linked to active DEF suggestion, Table Detection overlay | C-005 | [doc SRC-005], [doc SRC-006], [doc SRC-014] |
| 2 | Right DEF Form Pane | Tabs/Sections/Repeatable Subsections (`C-008`), batch accept/reject at entry level, vocabulary picker (`C-006`) | C-008, C-006 | [doc SRC-014], [doc SRC-015] |
| 3 | Dashboard Telemetry Modal | Overall & field-level *AI suggestion acceptance rate* grouped by DEF tab (`Study characteristics`, `Interventions`, `Populations`, `List of outcomes`) | - | [doc SRC-013] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| AI Suggested | AI models enabled on DEF fields | Suggestions shown inline; clicking flashes PDF highlight | [doc SRC-005], [doc SRC-014] |
| Table Mapping | AI table recognition invoked | Detected rows/columns mapped by human before batch extraction | [doc SRC-006], [doc SRC-012] |
| QA Review | First extraction complete | QA reviewer validates/cleans entries | [doc SRC-018] |

## Rules
- R-020, R-021, R-022 [doc SRC-005], [doc SRC-006], [doc SRC-012], [doc SRC-013].

## Not tested
- Live flashing PDF highlight coordinates and multi-page table spanning extraction accuracy (L4 observe-only).
