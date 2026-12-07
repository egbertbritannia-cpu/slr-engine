# Business Rules: State & Validation (Rayyan)

### R-001 Free Tier Quota Enforcement
- **Given** a user on the `$0` Free plan `[doc SRC-001]`
- **When** creating a 4th active review, inviting a 3rd collaborator, or creating a 2nd sample
- **Then** the UI/API enforces plan limits (`3` active reviews, `2` free reviewers, `1` sample) and prompts upgrade to Essential/Advanced `[doc SRC-001]`.

### R-002 S3 Presigned Upload Two-Phase Commit
- **Given** a bibliographic file (`RIS`, `BibTeX`, `EndNote`, or `CSV`) uploaded to Rayyan `[doc SRC-005]`
- **When** importing into a review
- **Then** the client MUST first fetch S3 presigned credentials from `GET /reviews/{id}/searches/new`, POST the file directly to AWS S3, and only then register `{s3_key, original_filename}` via `POST /searches` `[doc SRC-005]`.

### R-003 Archived Review Mutation Lock (`409`)
- **Given** a review that has been archived via `POST /reviews/{id}/archive` `[doc SRC-005]`
- **When** a client attempts state-mutating operations such as `set_blind` (or reads expecting live status)
- **Then** the API returns HTTP `409` (`ReviewNotLiveError` in SDK), requiring `POST /unarchive` before modification `[doc SRC-005]`, `[doc SRC-008]`.

### R-004 Non-Idempotent Blind Flip Toggle
- **Given** an active review with `is_blind` boolean state `[doc SRC-005]`
- **When** `POST /api/v1/reviews/{id}/blind` is called
- **Then** the server flips `is_blind` (`true <-> false`); concurrent requests can both read old state and toggle twice, cancelling out (`set_blind` SDK guard) `[doc SRC-005]`.

### R-005 Customization Encoding & Deletion Sentinel
- **Given** a screening vote, custom label, or exclusion reason applied via `/customize` or `/bulk_customizations` `[doc SRC-005]`
- **When** encoding payload values
- **Then** screening votes MUST use key `"included"` with `1` (Include), `0` (Maybe), `-1` (Exclude); exclusion reasons MUST use `"__EXR__"` prefix; and passing `-1` removes a label or exclusion reason `[doc SRC-005]`.

### R-006 Stage-Scoped Extraction Answer Serialization
- **Given** an extraction `question_id` belonging to `stage_id` `[doc SRC-005]`
- **When** submitting answers via `/customize`
- **Then** `scope` MUST equal `__SYSTEM__STAGE__{stage_id}__QUESTION__{question_id}` with `allow_string_value=true` and `plan[key]` serialized as a JSON string array of `{"text", "source_excerpt", "pages"}` replacing prior answers `[doc SRC-005]`.

### R-007 Export Filter Dependency (`include_exclusion_reasons_col`)
- **Given** a review export request (`GET /export.{csv|ris|bib|enw}`) `[doc SRC-005]`
- **When** requesting per-user `"Exclusion Reasons"` columns (`include_exclusion_reasons_col=1`)
- **Then** `all_decisions=1` MUST also be supplied, and array parameters MUST expand to repeated `key[]` query params `[doc SRC-005]`.
