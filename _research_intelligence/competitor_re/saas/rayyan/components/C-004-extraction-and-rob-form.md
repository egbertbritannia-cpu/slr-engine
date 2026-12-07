# C-004 Stage Extraction & RoB Form Renderer

## Purpose
Renders stage-scoped data extraction questions and Risk of Bias signaling domains with PDF excerpt linking. `[doc SRC-004]`, `[doc SRC-005]`

## Behavior
- Stores extraction responses as JSON arrays of `{"text": ..., "source_excerpt": ..., "pages": [...]}` inside `customize` under scope `__SYSTEM__STAGE__{stage_id}__QUESTION__{question_id}` with `allow_string_value=true`. `[doc SRC-005]`
- Supports multiple answers per question (notably used by Auto Extraction) and requires human approval to commit AI suggestions. `[doc SRC-003]`

## Used By
- `S-006`, `S-007`

## Not tested
- Exact JSON schema for RoB domain judgments when exported (`Q-003`).
