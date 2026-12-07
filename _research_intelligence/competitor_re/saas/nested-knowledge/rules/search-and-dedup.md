# Rules: Search, Bibliomine & Deduplication

### R-001 Automatic API search supports 6 built-in engines plus org-configured Embase
- Given a Nest in `S-005`
- When configuring an Automatic Search
- Then users can query `PubMed`, `EuropePMC`, `ClinicalTrials.gov`, `DOAJ`, `MAUDE`, and `OpenAlex` (plus `Embase` when connected at org level) using Boolean operators (`AND`, `OR`, `NOT`), optional date filters, and PubMed/Embase MeSH query translation
- Evidence: [doc SRC-009], [doc SRC-010], [doc SRC-027]
- Feature: F-001 · Screen: S-005

### R-002 Automatic Search query, engine, and date filter lock permanently upon creation
- Given a user creates an Automatic Search in `S-005`
- When the search is added to the Nest
- Then only the recurring `Schedule` (and optional Owner/Admin update email notifications) remains editable; `Query`, `Search Engine`, and `Date` cannot be modified afterward
- Evidence: [doc SRC-009]
- Feature: F-001 · Screen: S-005

### R-003 Embase integration requires dual Elsevier credentials at Organization level
- Given an Organization Owner or Admin opens `S-003` Integrations
- When connecting Embase for living/automatic search and `Embase Sync` metadata enrichment
- Then both a self-service Elsevier `API Key` and a manually issued `Institutional Token` (`apisupport@elsevier.com`) tied to that key must be saved, enabling Embase across all org Nests
- Evidence: [doc SRC-010]
- Feature: F-003 · Screen: S-003

### R-004 Bibliomine mines PDF citations via Cermine and enriches via PubMed then CrossRef
- Given a user uploads a landmark or prior-review PDF into `Bibliomine` (`S-005`)
- When mining cited references into the Nest
- Then `Cermine` extracts DOIs/titles, full bibliographic metadata is resolved from `PubMed` first and `CrossRef` second, and accepted records enter PRISMA under the parallel `Expert Recommendations` flow
- Evidence: [doc SRC-011], [doc SRC-012]
- Feature: F-004 · Screen: S-005

### R-005 Auto-deduplication removes matches on import and requires pre-clear export for full audit
- Given records are imported or fetched via search in `S-005`
- When AutoLit compares `DOI`, `PMID`, `PMCID`, and title
- Then duplicates are auto-removed into `S-006` (`Duplicate` within-search vs `Match` cross-search), and `Download Queue` must be clicked *before* `Clear Queue` because `Clear Queue` permanently purges the queue
- Evidence: [doc SRC-006]
- Feature: F-005 · Screen: S-006

### R-006 Duplicate Review supports metadata `Fill Fields` merge and `Keep Both` override
- Given a duplicate pair in `S-006`
- When a reviewer opens the Duplicate Review modal
- Then differing fields appear in red text, allowing inline edits, `Fill Fields` from the duplicate into the kept record, `Keep Both Records Separately` to restore false-positive duplicates, or `Keep only this record` to permanently drop the duplicate
- Evidence: [doc SRC-006]
- Feature: F-005 · Screen: S-006
