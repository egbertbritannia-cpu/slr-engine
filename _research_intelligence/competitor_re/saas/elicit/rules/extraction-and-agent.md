# Rules — Data Extraction, Reports & Research Agent (`elicit`)

### R-013: Extraction column count and multimodal extraction gated by plan tier
- **Given**: A user configures extraction columns in a Systematic Review or Report (`S-006`) `[doc SRC-002]`.
- **When**: Column count reaches plan ceilings (`Plus: 5`, `Pro: 20`, `Scale: 30`, `Enterprise: 40`) or figure/table extraction is requested `[doc SRC-002]`.
- **Then**: Columns beyond tier limits and multimodal figure/table extraction require upgrading to Scale (`$89/mo` annual) or Enterprise `[doc SRC-002]` `[inf] Q-005`.

### R-014: Extraction cells require sentence-level citation provenance
- **Given**: Elicit extracts structured values during `extracting_data` or Research Reports `[doc SRC-003]` `[doc SRC-008]`.
- **When**: A non-empty value is produced for a paper cell `[doc SRC-008]`.
- **Then**: Elicit pairs the cell value with clickable direct quotes (`C-004`) and source links (`85%` helpful sentence-cited data in `10.64898/2026.10.02.26364621`) `[doc SRC-008]` `[doc SRC-030]`.

### R-015: Qualitative synthesis supported; quantitative meta-analysis omitted
- **Given**: Extraction completes and `generating_report` produces `ReportResult` / `ReviewData` `[doc SRC-003]` `[doc SRC-014]`.
- **When**: A researcher needs statistical pooling (e.g., random-effects odds ratios, $I^2$, forest plots) `[doc SRC-020]` `[doc SRC-029]`.
- **Then**: Elicit exports tabular CSV/XLSX data for external R/RevMan pooling rather than computing statistical meta-analysis natively (`osf.io/cyu3m_v1`) `[doc SRC-016]` `[doc SRC-029]`.

### R-016: Ephemeral file upload limits & presigned PUT TTL
- **Given**: A client or user attaches custom documents via `POST /files` for Agent or Library import `[doc SRC-003]`.
- **When**: Upload parameters are validated `[doc SRC-003]`.
- **Then**: Each file is capped at `30 MiB`, at most `100` files per session/batch, `10 GB` aggregate pool, with a `30-minute` presigned upload URL `[doc SRC-003]`.

### R-017: Skills (`SKILL.md`) standardize Research Agent execution
- **Given**: A researcher attaches one or more Skills (`S-012`) to a Research Agent session `[doc SRC-017]`.
- **When**: The agent executes planning and synthesis turns (`POST /sessions/agents`) `[doc SRC-003]` `[doc SRC-017]`.
- **Then**: Active `PublicAgentSessionSkill` instructions govern tool selection and output structure and are auditable via `GET /sessions/agents/{id}/skills` `[doc SRC-003]` `[doc SRC-017]`.

### R-018: Library-first precedence and source-origin separation in Research Agent
- **Given**: A Research Agent session receives a scholarly question (`S-008`) `[doc SRC-015]`.
- **When**: The agent searches for supporting evidence `[doc SRC-015]`.
- **Then**: It queries the user's Library and accessible shared collections *before* querying the wider 138M corpus, and explicitly distinguishes Library sources from external search sources in `PublicAgentSessionSource` and prose responses `[doc SRC-003]` `[doc SRC-015]`.
