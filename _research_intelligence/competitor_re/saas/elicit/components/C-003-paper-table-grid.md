# C-003: Paper & Extraction Matrix Grid

- **Used on**: `S-003`, `S-004`, `S-005`, `S-006`, `S-007`, `S-009` `[doc SRC-004]` `[doc SRC-005]` `[doc SRC-022]`
- **Purpose**: Tabular evidence workbench rendering paper metadata, screening verdicts (`Include`/`Exclude` + per-criterion breakdown), and AI-extracted columns (up to `40` columns on Enterprise) `[doc SRC-002]` `[doc SRC-004]`.
- **State & Data**: Selected rows, column definitions, cell extraction values with provenance pointers, and CSV/XLSX export payload (`ReviewData`) `[doc SRC-003]` `[doc SRC-008]`.

## Not tested
Live scroll virtualization threshold (`5,000`–`40,000` rows) and column drag-reordering were not observed directly.
