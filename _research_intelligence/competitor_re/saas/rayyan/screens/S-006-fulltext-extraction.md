# S-006 Full-Text & Auto-Extraction Stage View

Dedicated stage workspace created by promoting `included` or `maybe` articles into a new Stage, attaching full-text PDFs via My Library, and answering custom data extraction forms (`[doc SRC-003]`, `[doc SRC-005]`).

## Visible Controls
- Stage selector & creator (`POST /stages`, `POST /stages/{stage_id}/import`) `[doc SRC-005]`
- PDF attachment picker (`POST /api/v1/my_library/import`) & secure viewer link (`GET /api/v1/fulltexts/{id}`) `[doc SRC-005]`
- Custom extraction form questions (`GET/POST /stages/{stage_id}/questions`) with multi-answer JSON support + `source_excerpt` & `pages` `[doc SRC-005]`
- ResearchPilot **Auto Extraction** overlay highlighting PDF text spans for human review & approval `[doc SRC-003]`

## Uses Components
- `C-002`, `C-004`

## Not tested
- Scanned/non-OCR PDF handling during Auto Extraction (`Q-002`).
