# FL-003: Sentence-Grounded Data Extraction, Quota Pause/Resume & Export

- **Goal**: Extract structured columns (`5`–`40` cols) from screened-in papers, inspect verbatim sentence citations, survive credit exhaustion via `pausedForInsufficientQuota`, and export multi-format deliverables `[doc SRC-002]` `[doc SRC-003]` `[doc SRC-008]` `[doc SRC-016]`.
- **Screens**: `S-006` -> `S-014` -> `S-007`
- **Steps**:
  1. Researcher defines extraction columns (and figure/table extraction on `Scale+`) within tier column caps (`R-013`, `[inf] Q-005`) `[doc SRC-002]` `[doc SRC-004]`.
  2. Worker executes extraction (`executionStage: extracting_data`) and populates `C-003` cells with verbatim sentence quotes & links inspectable in `C-004` (`R-014`) `[doc SRC-003]` `[doc SRC-008]`.
  3. If monthly usage or org weekly spend limit exhausts (`402 insufficient_quota`), session transitions cleanly to `pausedForInsufficientQuota` in `C-008` (`R-025`) `[doc SRC-003]`.
  4. After quota reset (`resetsAt`) or `$100` extra usage purchase on `S-014`, client/user invokes `POST /sessions/{sessionId}/resume` (`R-026`) `[doc SRC-002]` `[doc SRC-003]`.
  5. Upon `generating_report -> done`, user inspects `S-007` and exports stage `csv`/`xlsx` plus `pdf`/`docx`/`txt`/`bib`/`ris` (`R-015`) `[doc SRC-003]` `[doc SRC-016]`.

## Not tested
Live mid-extraction resume checkpoint consistency and Scale figure extraction accuracy were not executed.
