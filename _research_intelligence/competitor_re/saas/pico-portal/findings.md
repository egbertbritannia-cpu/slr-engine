# Findings

## Problems

| ID | Finding | Severity | Where | Evidence |
|---|---|---|---|---|
| B-001 | Steep learning curve and unintuitive UI labels/links reported by HTA evaluators (e.g. inviting members, uploading citations, finding criteria while screening). | high | Setup & Screening (`S-004`, `S-005`, `S-007`) | [doc SRC-012] |
| B-002 | `Ask AI` (`Enable AI Query`) for RoB & Data Extraction is NOT self-serve execution: users must contact Support with their project number to run batch queries. | high | RoB & Extraction (`S-009`, `S-010`) | [doc SRC-010] |
| B-003 | Semi-automated deduplication was slow (5h 07m total / 61 min mean per dataset) and had higher error rates (136 missed dupes, 16 removed singulars) than ASySD/Rayyan/Deduklick/EPPI-Reviewer in 2026 benchmark. | high | Deduplication (`S-006`) | [doc SRC-014] |
| B-004 | Priority screening (`Show Likely Includes First`) operates as an opaque black box: reviewers noted uncertainty about how records were reordered in real time. | medium | Screening (`S-007`) | [doc SRC-013] |
| B-005 | Data governance & privacy transparency gaps: May 2021 privacy policy retains `[insert your contact email or form link]` placeholder + AdSense DART text, and `PMC9327594` flagged unclear storage/backup disclosures. | high | Privacy & Compliance (`S-001`) | [doc SRC-003], [doc SRC-012] |
| B-006 | Data extraction UI judged "less than refined (though still workable)" in `PMC9327594`, and PICO-centric framing is awkward for non-PICO / qualitative reviews. | medium | Extraction & Setup (`S-003`, `S-010`) | [doc SRC-012] |
| B-007 | Manual PDF retrieval required unless bundled initially or covered by institutional LibKey subscription; exports route asynchronously via email links. | medium | Full-Text & Exports (`S-007`, `S-012`) | [doc SRC-011], [doc SRC-012] |

## Strengths
- **Clinically Validated Priority Screening (`F-006`)**: Johns Hopkins 8-review study & KDIGO 2024 guideline achieved `0.98` sensitivity when stopping at 95% estimated recall (`[doc SRC-004]`).
- **PICO Color-Coded Keyword Highlights + `Auto Advance` + Keyboard Hotkeys (`F-006`)**: Color-codes P/I/C/O/S keywords in abstracts with `Y`/`M`/`X`/Arrow shortcuts and batch sizes (`40`/`60`/`100`) (`[doc SRC-009]`).
- **Rich 8-Role RBAC & 5 Stage Workflows (`F-002`, `F-003`)**: Supports `Training & Calibration`, `Principal Reviewer` mandatory dual screening, `Judicator` adjudication, `Librarian`, `Assistant`, and `Viewer` (`[doc SRC-005]`, `[doc SRC-007]`).
- **Expressive `Domain` + Repeating `Set/Tab` Extraction Schema (`F-009`)**: Supports multiple study-design Domains and repeating Outcome tabs (`Outcome 1`, `Outcome 2`), plus Excel template upload (`[doc SRC-010]`).
- **15+ Import Formats, Confidence-Tiered Dedup (`Make Primary`) & Backward/Forward Snowball Reports (`F-004`, `F-005`, `F-012`)**: Comprehensive biomedical format support (`[doc SRC-008]`, `[doc SRC-011]`).
