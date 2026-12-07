# Parity Acceptance Tests: Parsifal (Web Flow)

| Rule | Acceptance check | Evidence |
|---|---|---|
| R-002 | Generating a suggested Boolean search string previews without overwriting an existing manual query. | [doc SRC-009] |
| R-003 | Studies scoring below a weighted QA cutoff score are flagged/filtered cleanly without deleting extraction data. | [doc SRC-005], [doc SRC-009] |
| R-006 | Pasting raw BibTeX text imports articles with BibTeX key, DOI, URL, year, and abstract preserved. | [doc SRC-007], [doc SRC-009] |
| R-011, R-012 | Typed extraction fields enforce schema types and unique `(paper_id, field_id)` integrity on Excel export. | [doc SRC-006], [doc SRC-009] |
