# S-009: Paper Library & Collections

- **Route**: `/library` `[doc SRC-022]`
- **Purpose**: Persistent personal and shared repository for uploaded PDFs, Zotero imports, saved search papers, collections, tags, smart deduplication, and 30-day trash recovery `[doc SRC-003]` `[doc SRC-007]` `[doc SRC-022]`.
- **Features**: `F-005`, `F-017`, `F-018`
- **Components**: `C-001`, `C-003`, `C-008`
- **Key Elements**:
  - Bulk PDF uploader (`<= 100` files, `<= 30 MiB`, `10 GB` pool via `POST /files` -> `POST /library/imports`) and Zotero sync trigger `[doc SRC-003]` `[doc SRC-022]`.
  - Collection sidebar (`LibraryCollection`) supporting `reader`/`writer`/`owner` sharing, tag filters, and 30-day soft-delete Trash view `[doc SRC-003]` `[doc SRC-022]`.
  - Smart deduplication conflict banner (`Q-001`, `Q-008`) triggered by Elicit ID, DOI, or title similarity `[doc SRC-003]` `[doc SRC-007]`.
- **Flows**: `FL-005`
- **Rules**: `R-004`, `R-006`, `R-019`, `R-020`

## Not tested
Live Zotero OAuth handoff and interactive near-duplicate merge UI (`Q-008`) were not tested under L4 rules.
