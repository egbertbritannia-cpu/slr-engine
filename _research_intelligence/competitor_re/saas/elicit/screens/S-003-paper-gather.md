# S-003: Multi-Tab Paper Gather

- **Route**: `/reviews/{id}/gather` `[doc SRC-006]` `[inf] Q-002`
- **Purpose**: Build a reproducible candidate corpus by layering multiple parallel search strategies, registry queries, Library collections, and RIS/BibTeX imports `[doc SRC-006]`.
- **Features**: `F-001`, `F-002`, `F-003`, `F-004`, `F-005`
- **Components**: `C-001`, `C-002`, `C-003`, `C-008`
- **Key Elements**:
  - `+` multi-tab `Paper sources` bar supporting Question Search, Keyword/Boolean Search, ClinicalTrials.gov (`545k` trials), Library Collections, and RIS/BibTeX upload `[doc SRC-006]` `[doc SRC-021]`.
  - Corpus filters including retraction status (`exclude_retracted`, `include_retracted`, `only_retracted`) and publication-year/study-type filters `[doc SRC-003]`.
  - Candidate paper preview grid with deduplication status (`R-004`) `[doc SRC-006]` `[doc SRC-007]`.
- **Flows**: `FL-001`
- **Rules**: `R-001`, `R-002`, `R-003`, `R-004`, `R-005`

## Not tested
Exact per-tab max result pagination and duplicate count reconciliation banners in the live Gather SPA were not exercised.
