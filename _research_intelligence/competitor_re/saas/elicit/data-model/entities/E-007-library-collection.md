# E-007: LibraryCollection

- **Schema Name**: `LibraryCollection` `[doc SRC-003]`
- **Purpose**: Named folder grouping `LibrarySource` records for scoping Systematic Reviews or Research Agent sessions `[doc SRC-003]` `[doc SRC-022]`.
- **Key Fields**:
  - `id` (`string`), `name` (`string`), `description` (`string`) `[doc SRC-003]`.
  - `role` (`owner | writer | reader`), `kind` (`personal | group`), `sharedVia` (`direct | organization`) `[doc SRC-003]`.
  - `sourceCount` (`integer`), `links` (`object`) `[doc SRC-003]`.
- **Relationships**: Many-to-many with `LibrarySource` (`E-006`) via `/library/collections/{collectionId}/sources` `[doc SRC-003]`.
