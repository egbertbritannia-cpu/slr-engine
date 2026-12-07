# Rules: Import, Deduplication & Screening

### R-001 Direct database fetch accepts query strings for PubMed and search URLs for OpenAlex/ERIC
- Given a user importing studies via `Scientific database` in `S-004`
- When choosing `PubMed` vs `OpenAlex`/`ERIC`
- Then PubMed accepts a copied Advanced Search query string while OpenAlex and ERIC accept the copied search-results URL
- Evidence: [doc SRC-005], [doc SRC-014]
- Feature: F-003 · Screen: S-004

### R-002 Auto-deduplication preserves reversible unmerge control
- Given studies imported from multiple databases in `S-004`
- When Silvi automatically groups duplicates (`S-005`)
- Then each grouped study displays a duplicate count badge and allows `This is not a duplicate` to split records or manual multi-select `Duplicate` merging
- Evidence: [doc SRC-006]
- Feature: F-004 · Screen: S-005

### R-003 Bulk screening displays all selected abstracts simultaneously before bulk decision
- Given multiple studies selected in `S-005` via `Ctrl+Click` or `Shift+Down` (optionally combined with keyword search)
- When viewing the abstract pane
- Then Silvi renders all selected abstracts together with keyword highlighting before enabling `Include all` / `Exclude all`
- Evidence: [doc SRC-007], [doc SRC-014]
- Feature: F-005 · Screen: S-005

### R-004 AI screening requires at least 1 included and 1 excluded study plus explicit criteria prompts
- Given a `Silvi Plus` project (`S-005`, `S-006`)
- When initiating `Screen studies`
- Then at least 1 study must be manually included and 1 excluded, paired with a project description and natural-language exclusion criterion prompts
- Evidence: [doc SRC-008], [doc SRC-014]
- Feature: F-006 · Screen: S-005, S-006

### R-005 Only Project Owners can view AI screening `Suggestions` filters
- Given an active review with AI screening completed (`S-005`)
- When opening the Filters popover (`C-003`)
- Then the `Suggestions` filter class (`Include` / `Exclude` by criterion) is visible strictly to the Project Owner and hidden from non-owner collaborators
- Evidence: [doc SRC-015]
- Feature: F-006 · Screen: S-005

### R-006 AI screening decisions require explicit human `Use AI decisions` approval
- Given AI screening predictions displayed on studies (`S-005`)
- When reviewing `Suggestions -> Exclude -> [criterion]`
- Then AI predictions remain non-binding suggestions until the owner reviews abstracts, removes exceptions (`X`), and clicks `Use AI decisions`
- Evidence: [doc SRC-008], [doc SRC-015]
- Feature: F-006 · Screen: S-005
