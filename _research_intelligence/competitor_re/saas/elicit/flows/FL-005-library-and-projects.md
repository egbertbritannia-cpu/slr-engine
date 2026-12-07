# FL-005: Library Ingestion, Zotero Import, Collections & Sharing

- **Goal**: Ingest personal/team PDFs or Zotero references into persistent `LibrarySource` records, deduplicate cleanly, organize collections, and enforce 30-day trash & RBAC sharing `[doc SRC-003]` `[doc SRC-007]` `[doc SRC-022]`.
- **Screens**: `S-009` -> `S-013` -> `S-010`
- **Steps**:
  1. User uploads PDFs (`POST /files` -> `POST /library/imports` async `202`) or triggers Zotero import / `POST /library/sources` (`R-019`) `[doc SRC-003]` `[doc SRC-022]`.
  2. If `Premium PDF parsing` is enabled on `S-013`, heavy parsing draws from the monthly credit pool on ingest (`R-020`) `[doc SRC-012]` `[doc SRC-022]`.
  3. `onDuplicate` resolves matches via Elicit ID, DOI, or title similarity (`R-004`, `[inf] Q-008`) `[doc SRC-003]` `[doc SRC-007]`.
  4. User groups items into `LibraryCollection` folders and shares them (`reader`, `writer`, `owner`) or attaches Project context files on `S-010` (`R-021`, `R-022`) `[doc SRC-003]` `[doc SRC-019]`.
  5. Deleting a `LibrarySource` moves it to a 30-day soft-delete trash rather than immediate purge (`R-019`); deleting a Project file leaves active session references and already-issued 30-min download URLs intact (`R-022`) `[doc SRC-003]` `[doc SRC-022]`.

## Not tested
Live 30-day trash restore UI and collection copy-on-share quota accounting (`Q-010`) were not observed directly.
