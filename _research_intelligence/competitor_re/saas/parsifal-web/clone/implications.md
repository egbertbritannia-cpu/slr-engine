# Implications for `slr-engine`: Parsifal (Web Flow)

## Copy (Clean-Room)
- **Typed Data Extraction Fields (`F-005`)**: Add `Boolean`/`Integer`/`Float`/`Date`/`Select One`/`Select Many` validation to `slr-engine` custom extraction columns (`SCR-07`).
- **Weighted Quality Assessment Cutoff (`F-004`, `F-009`)**: Extend `study_rubrics` (`workflows/synthesis/rubric.py`) to optionally compute weighted rubric scores + cutoff threshold.
- **Raw BibTeX Paste (`F-006`)**: Add a raw BibTeX paste textarea alongside `.bib`/`.ris` file upload in `SCR-03`.

## Avoid
- **Parsifal's Data Integrity & Reliability Bugs (`B-001`–`B-010`)**: `slr-engine`'s local-first Windows SQLite WAL architecture completely eliminates hosted `HTTP 500` login lockouts (`#163`–`#165`), while immutable `protocol_versions` and strict foreign keys prevent `#133` and `#162`.
