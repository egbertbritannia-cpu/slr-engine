# C-001 Facet Filter & Query Bar

## Purpose
Left-hand collapsible tree of 15+ faceted filters driving paginated workbench queries (`SEARCH /api/v1/reviews/{id}/results` + `GET /facets`). `[doc SRC-001]`, `[doc SRC-005]`

## Behavior
- Combines inclusion status, exclusion reasons, custom labels, Include/Exclude highlighted keywords, full-text availability (`extra[fulltext_types][]=pr`), and stages using form-encoded nested `extra[...]` parameters to avoid GET URL truncation. `[doc SRC-005]`
- Pre-populates default Inclusion/Exclusion keyword lists in new reviews, which PMC usability evaluators flagged as noisy when irrelevant to the domain. `[doc SRC-009]`

## Used By
- `S-001`, `S-002`, `S-004`, `S-008`

## Not tested
- Exact keyboard focus navigation order across nested facet accordions (`Q-001`).
