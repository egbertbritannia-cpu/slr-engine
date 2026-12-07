# S-006 Full-Text Retrieval & Extraction Form Runner

Full-text procurement and structured extraction view supporting repeatable child forms (`is_repeatable`, `parent_form_id`), PDF attachments, and Smart Evidence Extraction (`SEE`) (`[doc SRC-001]`, `[doc SRC-003]`, `[doc SRC-005]`).

## Visible Controls
- Full-text procurement links (`display_doi`, `display_reprints`, `display_ccc` RightFind, `display_openurl`, Unpaywall, internal e-library, PMC auto-fetch) `[doc SRC-001]`, `[doc SRC-003]`, `[doc SRC-005]`
- Attachment manager (`GET/POST /references/{refid}/attachments`, `attachments/{aid}`) `[doc SRC-005]`
- Repeatable/clonable extraction forms (`is_repeatable`, `allow_clone`, `ResponseSetSubmissionTemplate`) `[doc SRC-005]`
- Smart Evidence Extraction (`SEE`) AI suggestions with linked table/text evidence (`ai_evidence`) `[doc SRC-003]`, `[doc SRC-005]`

## Uses Components
- `C-003`, `C-004`

## Not tested
- In-browser PDF table parsing UI for SEE (`Q-003`).
