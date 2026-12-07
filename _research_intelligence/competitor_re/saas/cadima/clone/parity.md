# Parity Acceptance Tests: CADIMA

| Rule | Acceptance check | Evidence |
|---|---|---|
| R-004, R-005 | Adding a new search batch updates the merged pool and deduplication queue without erasing prior screening decisions. | [doc SRC-002] |
| R-006 | Pilot sample kappa check computes Cohen's $\kappa$ before unlocking full V1 screening. | [doc SRC-006], [doc SRC-007] |
| R-011 | One full-text included paper can spawn `1..N` discrete `Study` records for extraction/appraisal. | [doc SRC-002], [doc SRC-006] |
| R-013 | Generated `.xlsx` extraction sheet can be edited offline and re-imported cleanly with study ID validation. | [doc SRC-006], [doc SRC-007] |
