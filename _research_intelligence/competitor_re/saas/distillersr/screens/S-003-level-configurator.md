# S-003 Level & Workflow Configurator

Administrative setup view controlling per-Level screening/QC/AI rules (`LevelSettings`) and attached form trees (`LevelFormSettings`) (`[doc SRC-005]`).

## Visible Controls
- Reviewer quorum & assignment (`users_to_process`, `users_to_exclude`, `agreement_level`, `disagreement_result`, `bypass_final_reviewer`) `[doc SRC-005]`
- Quality Control toggles (`enable_qc`, `enable_continuous_qc`, `qc_select_response`) `[doc SRC-005]`
- AI & Highlight toggles (`enable_rerank`, `smart_pico_highlighting`, `smart_ae_highlighting`, `ai_evidence`, `ai_suggestions`, `daisy_exclude_old_levels`, `daisy_submit_response`) `[doc SRC-005]`
- Form hierarchy & automation builder (`POST /forms`, `/questions`, `/answers`, `parent_form_id`, `is_repeatable`, `allow_clone`, `auto_submit`, `fully_automated_form_reference`) `[doc SRC-005]`

## Uses Components
- `C-002`

## Not tested
- Exact visual form-tree drag-and-drop editor and validation error dialogs (`Q-001`).
