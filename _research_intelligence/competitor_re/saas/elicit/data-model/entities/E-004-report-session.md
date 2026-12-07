# E-004: ReportSession

- **Schema Name**: `ReportSessionDetail` `[doc SRC-003]`
- **Purpose**: Single-question automated synthesis session (`POST /sessions/reports`) producing inline-cited prose plus multi-format exports `[doc SRC-003]` `[doc SRC-014]`.
- **Key Fields**:
  - `sessionId` (`string`), `type` (`string`), `url` (`string`), `isPublic` (`boolean`) `[doc SRC-003]`.
  - `status` (`processing | pausedForInsufficientQuota | completed | failed | unknown`) `[doc SRC-003]`.
  - `executionStage` (`gathering_sources | screening_abstract | screening_fulltext | extracting_data | generating_report | done | null`) `[doc SRC-003]`.
  - `result` (`ReportResult`), `exportsStatus` (`ready | generating | unavailable`) `[doc SRC-003]`.
  - `pdfUrl`, `docxUrl`, `txtUrl`, `bibUrl`, `risUrl` (`string | null`), `links` (`SessionLinks`) `[doc SRC-003]`.
- **Relationships**: Optionally attached to `Project` (`E-008`) and shared via `SessionShare` (`E-012`) `[doc SRC-003]`.
