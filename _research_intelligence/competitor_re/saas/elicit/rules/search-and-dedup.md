# Rules — Search & Deduplication (`elicit`)

### R-001: Search result caps enforced per plan tier
- **Given**: A client submits `POST /search/papers` with `maxResults` exceeding its subscription tier cap (`Pro: 300`, `Scale: 500`, `Enterprise: 10,000`) `[doc SRC-003]`.
- **When**: The API validates the request body `[doc SRC-003]`.
- **Then**: Elicit rejects the request with `400 invalid_request` rather than truncating silently `[doc SRC-003]`.

### R-002: Multi-tab Gather merges heterogeneous query modes
- **Given**: A researcher opens multiple tabs in Systematic Review Gather (`Question`, `Keyword/Boolean`, `ClinicalTrials.gov`, `Library`, `RIS/BibTeX`) `[doc SRC-006]`.
- **When**: The researcher selects tabs to promote into Abstract Screening `[doc SRC-006]`.
- **Then**: Elicit merges candidates from the selected tabs into a unified candidate set while preserving search history per tab `[doc SRC-006]`.

### R-003: Retraction status filtering at search time
- **Given**: A search executes against Elicit's 138M-paper corpus `[doc SRC-003]` `[doc SRC-021]`.
- **When**: `PaperFilters.retracted` is set to `exclude_retracted`, `include_retracted`, or `only_retracted` `[doc SRC-003]`.
- **Then**: Results are deterministically filtered by known retraction flags prior to ranking/return `[doc SRC-003]`.

### R-004: Multi-signal deduplication on Elicit ID, DOI, and title similarity
- **Given**: Papers are merged across Gather tabs or added via `POST /library/sources` `[doc SRC-003]` `[doc SRC-007]`.
- **When**: An incoming record matches an existing record on Elicit corpus ID, DOI, or semantic/title similarity `[doc SRC-003]` `[doc SRC-007]` `[inf] Q-001`.
- **Then**: Elicit applies the `onDuplicate` policy (`skip` or surface near-duplicate match) without silently duplicating identical DOI/Elicit ID records `[doc SRC-003]` `[doc SRC-007]`.

### R-005: Corpus weekly lag and incomplete-listing exclusion
- **Given**: Semantic Scholar (`200M+`), OpenAlex (`243M`), and PubMed (`33M+`) are ingested into Elicit's index `[doc SRC-021]`.
- **When**: Weekly corpus synchronization runs `[doc SRC-021]`.
- **Then**: Incomplete listings are stripped down to ~138M usable records, creating up to a one-week freshness lag for newly published preprints/articles `[doc SRC-021]`.

### R-006: Non-deterministic repeat search and synthesis outputs
- **Given**: A user runs the exact same natural-language query twice across time or retries `[doc SRC-023]`.
- **When**: Rolling model/index updates occur or intentional query/LLM randomization executes `[doc SRC-023]`.
- **Then**: Elicit may return a different paper ranking or synthesis phrasing, violating strict bit-for-bit reproducibility unless inputs are frozen via uploaded RIS/Library collections `[doc SRC-020]` `[doc SRC-023]`.
