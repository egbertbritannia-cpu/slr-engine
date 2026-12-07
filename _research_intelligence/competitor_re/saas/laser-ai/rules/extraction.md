# Rules: Data Extraction, Vocabularies & QA

### R-018 Relational DEF hierarchy preserves group-level arm/outcome links across form versions
- Given a Data Extraction Form (`S-011`) organized as `Tabs -> Sections -> Subsections -> Fields` with repeating groups (arms, outcomes, timepoints)
- When a manager creates a new DEF version during an ongoing extraction stage
- Then existing group-level links between outcomes and study arms are preserved (`v1.9.0`), and earlier form versions remain inspectable in General Settings preview
- Evidence: [doc SRC-014], [doc SRC-015], [doc SRC-022]
- Feature: F-014 · Screen: S-011

### R-019 Controlled vocabularies are governed at Organization level and consumed hierarchically in projects
- Given an Organization has `Owner`, `Administrator`, and `Data Manager` roles
- When creating or editing Controlled Vocabularies (`Parent -> Child -> Sibling`) in `S-003`
- Then only `Owner`, `Administrator`, and `Data Manager` can modify organization vocabularies, while Project Managers can load and adapt them into project DEFs
- Evidence: [doc SRC-021]
- Feature: F-015 · Screen: S-003

### R-020 AI text extraction suggestions bind directly to flashing PDF evidence spans
- Given AI extraction models populate fields in `S-012`
- When a reviewer clicks an AI suggestion in the DEF pane
- Then the PDF viewer (`C-005`) scrolls to and briefly flashes the underlined source passage, requiring the reviewer to accept, modify, or reject before saving
- Evidence: [doc SRC-005], [doc SRC-012], [doc SRC-014]
- Feature: F-016 · Screen: S-012

### R-021 Batch table extraction requires mandatory human mapping and validation
- Given the AI table extractor detects table rows, columns, and cells in `S-012`
- When extracting multiple rows/columns into repeating DEF subsections
- Then the researcher must first map table elements to DEF fields, and human review/validation is mandatory for all batch-extracted table data (optional only for single-value extractions)
- Evidence: [doc SRC-006], [doc SRC-012]
- Feature: F-017 · Screen: S-012

### R-022 Data Extraction dashboard tracks per-field AI suggestion acceptance rate for pilot calibration
- Given a pilot sample of studies has been extracted in `S-012`
- When the manager opens the Data Extraction dashboard acceptance details
- Then the system reports overall and per-field suggestion counts and human acceptance percentages grouped by DEF tab (`Study characteristics`, `Interventions`, `Populations`, `List of outcomes`) so low-acceptance fields can be recalibrated before full extraction
- Evidence: [doc SRC-013], [doc SRC-014]
- Feature: F-018 · Screen: S-012
