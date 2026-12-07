# FL-001: Multi-Tab Gather & Deduplicated Corpus Construction

- **Goal**: Assemble a unified, deduplicated candidate corpus across Question Search, Keyword/Boolean Search, ClinicalTrials.gov, Library Collections, and RIS/BibTeX uploads inside a Systematic Review `[doc SRC-004]` `[doc SRC-006]`.
- **Screens**: `S-001` -> `S-002` -> `S-003`
- **Steps**:
  1. Researcher initializes Systematic Review on `S-002` (or `POST /sessions/systematic-reviews`) with research question and PICO additional context (`R-007`) `[doc SRC-003]` `[doc SRC-004]`.
  2. On `S-003`, researcher opens multiple tabs in `C-002`: semantic Question Search (`POST /search/papers` `searchMode: semantic`), Keyword/Boolean Search (`searchMode: keyword`), ClinicalTrials.gov (`POST /search/trials`), existing Library collections, and RIS/BibTeX imports (`R-001`, `R-002`) `[doc SRC-003]` `[doc SRC-006]`.
  3. Retraction filters (`PaperFilters.retracted`) exclude or isolate retracted records (`R-003`) `[doc SRC-003]`.
  4. Elicit deduplicates merged candidates by Elicit ID, DOI, and title/semantic similarity (`R-004`, `[inf] Q-001`) `[doc SRC-007]`.
  5. Researcher selects which search tabs feed into `screening_abstract` (`R-005`) `[doc SRC-006]`.

## Not tested
Live multi-tab merge latency at 5,000+ records and exact duplicate merge precedence UI (`Q-001`) were not exercised.
