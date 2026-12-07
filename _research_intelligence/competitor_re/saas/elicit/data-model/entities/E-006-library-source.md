# E-006: LibrarySource

- **Schema Name**: `LibrarySource` `[doc SRC-003]`
- **Purpose**: Persistent cloud paper record created via PDF upload (`POST /library/imports`), Zotero sync, or search save (`POST /library/sources`) `[doc SRC-003]` `[doc SRC-022]`.
- **Key Fields**:
  - `id` (`string`), `title` (`string | null`), `authors` (`array`), `year` (`integer | null`), `venue` (`string | null`), `abstract` (`string | null`) `[doc SRC-003]`.
  - `doi` (`string | null`), `url` (`string | null`), `elicitId` (`string | null`), `pdfUrls` (`array`), `collectionIds` (`array`) `[doc SRC-003]`.
  - `role` (`writer | reader`), `fullTextStatus` (`pending | available | unavailable`), `createdAt`, `updatedAt`, `links` (`object`) `[doc SRC-003]`.
- **Relationships**: Belongs to one or more `LibraryCollection` (`E-007`) folders; prioritized by `AgentSession` (`E-005`) before external corpus search `[doc SRC-003]` `[doc SRC-015]`.
