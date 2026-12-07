# S-007: Research Report Viewer & Export

- **Route**: `/reports/{id}` `[doc SRC-003]` `[doc SRC-014]`
- **Purpose**: Display synthesized prose report with inline verifiable citations, structured extraction table (`135` Pro / `200` Scale sources), and multi-format export options `[doc SRC-002]` `[doc SRC-003]` `[doc SRC-014]` `[doc SRC-016]`.
- **Features**: `F-011`, `F-012`, `F-021`, `F-022`
- **Components**: `C-001`, `C-003`, `C-004`, `C-008`
- **Key Elements**:
  - Prose report renderer (`ReportResult.report` / `ReviewData.report.result`) with clickable inline citation badges opening `C-004` `[doc SRC-003]` `[doc SRC-014]`.
  - Export bar for `PDF`, `DOCX`, `TXT`, `BIB`, `RIS` (`ReportData.report.*`), plus CSV/XLSX table exports `[doc SRC-003]` `[doc SRC-016]`.
  - Public/private share controls (`POST /sessions/{id}/shares`, `PUT /sessions/{id}/shares/public`) `[doc SRC-003]`.
- **Flows**: `FL-003`
- **Rules**: `R-015`, `R-025`, `R-026`

## Not tested
Live DOCX formatting fidelity and inline citation hover preview latency were not tested under L4 rules.
