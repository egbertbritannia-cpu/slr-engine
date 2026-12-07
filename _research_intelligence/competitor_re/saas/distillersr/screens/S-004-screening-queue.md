# S-004 Screening & AI Re-Rank Queue

Active reviewer queue presenting references filtered by Level/Form response status (`POST /levels/{lid}/forms/{fid}/references`), AI Re-Rank priority order, and PICO/AE highlights (`[doc SRC-005]`, `[doc SRC-015]`).

## Visible Controls
- Reference metadata card (`title`, `author`, optional `hide_abstract`, `randomize_title`, `ref_history`) `[doc SRC-005]`
- Smart PICO & Smart Adverse Event (AE) highlighted tokens (`smart_pico_highlighting`, `smart_ae_highlighting`) `[doc SRC-005]`
- Form response submission panel (`ResponseSetSubmissionTemplate` with `mandatory`, `available_answers`, `inclusion_status`, `save_draft`) `[doc SRC-005]`
- AI suggestion & exclusion double-check banner (`ai_suggestions`) `[doc SRC-001]`, `[doc SRC-005]`

## Uses Components
- `C-002`, `C-003`

## Not tested
- Exact keyboard shortcut bindings inside the web form runner (`Q-001`).
