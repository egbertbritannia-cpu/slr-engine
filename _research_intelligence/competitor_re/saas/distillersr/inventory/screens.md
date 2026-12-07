# Screen Inventory: DistillerSR

| ID | Screen | Purpose | Key Components | Source |
|---|---|---|---|---|
| S-001 | Cross-Project Dashboard & Project Folders | Access assigned Cross-Project Tasks, manage projects (1-150 cap), and group Project Folders | `C-001` | `[doc SRC-001]`, `[doc SRC-005]` |
| S-002 | Reference Import, Tags & LitConnect Setup | Import search files, attach custom `TagResponse` fields/labels, configure LitConnect auto-alerts | `C-001` | `[doc SRC-001]`, `[doc SRC-005]` |
| S-003 | Level & Workflow Configurator | Configure `LevelSettings` (`users_to_process`, `agreement_level`, `enable_qc`, `enable_rerank`, `ai_suggestions`) & `LevelFormSettings` | `C-002` | `[doc SRC-003]`, `[doc SRC-005]` |
| S-004 | Screening & AI Re-Rank Queue | Screen references against active Level-Forms with PICO/AE highlights, AI Re-Rank ordering, and Reference Allocation Filters | `C-002`, `C-003` | `[doc SRC-005]`, `[doc SRC-010]`, `[doc SRC-015]` |
| S-005 | Conflict Resolution & Continuous QC Queue | Adjudicate disagreements (`disagreement_result`) and audit QC-selected responses (`qc_select_response`) | `C-002` | `[doc SRC-005]` |
| S-006 | Full-Text Retrieval & Extraction Form Runner | Fetch PDFs via DOI/Unpaywall/PMC/RightFind, run repeatable nested extraction forms + SEE AI evidence highlights | `C-003`, `C-004` | `[doc SRC-001]`, `[doc SRC-003]`, `[doc SRC-005]` |
| S-007 | Datarama Reporting & PRISMA Generator | Build `DataramaRequest` queries (`jmespath`, `consensus_filter`, `show_evidence`), save/schedule reports, export PRISMA diagram | `C-004` | `[doc SRC-003]`, `[doc SRC-005]` |
| S-008 | CuratorCR & Smart Chat / MCP Workspace | Browse reusable validated evidence across reviews (`curator-repositories`) and query corpus via Smart Chat or MCP | `C-003` | `[doc SRC-001]`, `[doc SRC-003]`, `[doc SRC-005]` |
