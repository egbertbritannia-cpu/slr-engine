# FL-005: Tabular/Citation Export & Token Re-Download Gate

- **Goal**: Export Literature Review or SLR tables and citations (`CSV`, `BibTeX`, `RIS`), exposing the documented export bugs and token re-download fees `[doc SRC-011]` `[doc SRC-016]`.
- **Screens**: `S-002` / `S-004` -> `S-010`
- **Steps**:
  1. User completes a matrix search or SLR extraction and opens `S-010` (`C-007`) `[doc SRC-011]` `[doc SRC-016]`.
  2. Selecting export or retrieving a prior search triggers hundreds of token deductions (`R-019`, `692334c8...`) `[doc SRC-016]`.
  3. Export generates file output—where independent SLR benchmarking (`osf.io/cyu3m_v1`) encountered critical export defects forcing evaluation termination (`R-018`, `[inf] Q-002`) `[doc SRC-011]`.

## Not tested
Live CSV/RIS byte output and exact token charge formula on download (`Q-001`, `Q-002`) were not observed directly.
