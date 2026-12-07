# E-001: Paper

- **Schema Name**: `Paper` `[doc SRC-003]`
- **Purpose**: Canonical scholarly paper metadata returned by `POST /search/papers` across Elicit's 138M-paper deduplicated corpus `[doc SRC-003]` `[doc SRC-021]`.
- **Key Fields**:
  - `elicitId` (`string | null`): Elicit internal canonical paper identifier `[doc SRC-003]`.
  - `title` (`string`), `authors` (`array`), `year` (`integer | null`), `abstract` (`string | null`) `[doc SRC-003]`.
  - `doi` (`string | null`), `pmid` (`string | null`), `venue` (`string | null`), `citedByCount` (`integer | null`) `[doc SRC-003]`.
  - `urls` (`array`), `studyTypeTags` (`array`), `journalQuartile` (`integer | null`), `fullTextUrl` (`string | null`) `[doc SRC-003]`.
- **Relationships**: Linked into `LibrarySource` (`E-006`) via `elicitId`/`doi` and evaluated in `SystematicReviewSession` (`E-003`) `[doc SRC-003]`.
