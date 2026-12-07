# C-002 Dynamic Level-Form Runner

## Purpose
Renders hierarchical, repeatable, and conditionally triggered screening/extraction forms driven by `LevelSettings`, `LevelFormSettings`, and `ResponseSetSubmissionTemplate`. `[doc SRC-005]`

## Behavior
- Supports draft saving (`save_draft`), mandatory question enforcement (`mandatory`), answer option inclusion semantics (`inclusion_status`), repeatable sub-forms (`parent_form_id`, `is_repeatable`), and response cloning (`allow_clone`). `[doc SRC-005]`
- Enforces quorum (`users_to_process`), exclusion lists (`users_to_exclude`), and conflict triggers (`agreement_level`, `disagreement_result`). `[doc SRC-005]`

## Used By
- `S-003`, `S-004`, `S-005`

## Not tested
- Client-side calculation expression syntax (`built-in form calculations` `[doc SRC-003]`) (`Q-001`).
