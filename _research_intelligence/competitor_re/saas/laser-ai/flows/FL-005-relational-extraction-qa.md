# FL-005 Relational DEF Configuration, AI Extraction & QA
User goal: Build a relational Data Extraction Form, accept/verify AI text and table suggestions with PDF highlights, and pass QA. · Features: F-014, F-015, F-016, F-017, F-018 · Status: L4-doc-reconstructed

Happy path: ~8 setup clicks + 1 click per verified suggestion/batch entry [doc SRC-005], [doc SRC-006], [doc SRC-013], [doc SRC-014], [doc SRC-015].

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-011 | Build DEF (`Tabs -> Sections -> Subsections -> Fields`) or load template; bind Vocabularies & AI models | Saves draft or published form version (`R-018`) | [doc SRC-014], [doc SRC-015], [doc SRC-022] |
| 2 | S-012 | Run pilot extraction & inspect *AI suggestion acceptance rate* | Dashboard shows per-field acceptance % for calibration (`R-022`) | [doc SRC-013] |
| 3 | S-012 | Click AI text suggestion in DEF | Scrolls PDF viewer (`C-005`) and flashes underlined source span (`R-020`) | [doc SRC-005], [doc SRC-014] |
| 4 | S-012 | Run AI Table Extractor: map detected table rows/columns to DEF fields & batch-review | Extracts table cells into repeating DEF subsections; requires human validation (`R-021`) | [doc SRC-006], [doc SRC-012] |
| 5 | S-012 | Map vocabulary terms & submit to QA stage | QA reviewer validates/cleans extracted records before Results export | [doc SRC-018], [doc SRC-021] |

## Branches and errors
| At step | Condition | What happens | Evidence |
|---|---|---|---|
| 1 | Form modified after extraction starts | New form version created; `v1.9.0` preserves group-level arm/outcome links | [doc SRC-014] |
| 4 | Non-standard complex multi-header table | Human manually remaps cells or overrides values | [doc SRC-012] |

## Diagram
```mermaid
flowchart LR
    DEF[S-011 Build Relational DEF] --> Pilot[Pilot + Acceptance Rate]
    Pilot --> Ext[S-012 Text/Table AI Extraction]
    Ext -->|Click Suggestion| Flash[C-005 Flash PDF Span]
    Flash --> QA[QA Stage Validation]
```

## Not tested
- Exact QA conflict resolution UI between First Extractor and QA Reviewer (L4 observe-only).
