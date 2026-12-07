# C-002 Customization Decision & Label Bar

## Purpose
Unified action strip recording screening votes, exclusion reasons, and user tags against single articles (`POST /customize`) or batches (`POST /bulk_customizations`). `[doc SRC-005]`

## Behavior
- Encodes decisions as `key="included"` with integer values `1` (Include), `0` (Maybe), `-1` (Exclude). `[doc SRC-005]`
- Encodes exclusion reasons by prefixing `"__EXR__"` to the key and passing `-1` to remove a tag/reason. `[doc SRC-005]`
- Optionally attaches `stage_id` (`__SYSTEM__STAGE__{stage_id}`) so full-text/extraction decisions do not overwrite Title & Abstract review-level votes. `[doc SRC-005]`

## Used By
- `S-003`, `S-004`, `S-006`

## Not tested
- Conflict behavior if `customize` is called simultaneously by two reviewers on the same article when `is_blind=false` (`Q-003`).
