# E-003: SystematicReviewSession

- **Schema Name**: `SystematicReviewSessionDetail` `[doc SRC-003]`
- **Purpose**: Async 6-stage systematic review state machine (`POST /sessions/systematic-reviews`) `[doc SRC-003]` `[doc SRC-004]`.
- **Key Fields**:
  - `sessionId` (`string`), `type` (`string`), `url` (`string`), `isPublic` (`boolean`) `[doc SRC-003]`.
  - `status` (`processing | pausedForInsufficientQuota | completed | failed | unknown`) `[doc SRC-003]`.
  - `executionStage` (`gathering_sources | screening_abstract | screening_fulltext | extracting_data | generating_report | done | null`) `[doc SRC-003]`.
  - `data` (`ReviewData`: stage CSV/XLSX URLs for `search`, `screen`, `fulltext`, `extract` plus `report`), `dataFreshness` (`string | null`), `exportsStatus` (`ready | generating | unavailable`) `[doc SRC-003]`.
  - `error` (`object | null`), `links` (`SessionLinks`: `self`, `resume`) `[doc SRC-003]`.
- **Relationships**: Attaches to `Project` (`E-008`) and shares via `SessionShare` (`E-012`) `[doc SRC-003]`.
