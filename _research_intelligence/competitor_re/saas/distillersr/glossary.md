# Glossary: DistillerSR

| Term | Product meaning | Equivalent in `slr-engine` | Source |
|---|---|---|---|
| Project | Top-level systematic review container (`id`, `name`) holding reference fields, levels, forms, labels, tags, and saved Datarama reports. | Project workspace (`projects` / SQLite DB) | `[doc SRC-005]` |
| Review Level | Ordered screening/extraction stage (`levelId`, `type`, `agreement_level`, `enable_qc`, `enable_rerank`) controlling reviewer counts and conflict rules. | Screening/extraction workflow stages (`SCR-04`, `SCR-05`, `SCR-07`) | `[doc SRC-005]` |
| Level-Form | Form attached to a Level (`parent_form_id`, `is_repeatable`, `display_order`, `auto_submit`, `daisy_submit_response`) containing structured questions & answer options. | `protocol_versions` schema / `SCR-07` extraction columns | `[doc SRC-005]` |
| DAISY | DistillerSR's internal AI decision/exclusion engine referenced in `LevelFormSettings` (`daisy_exclude_old_levels`, `daisy_submit_response`, `fully_automated_form_reference`). | `ai/screening_v1` & `ai/screening_v2` | `[doc SRC-005]` |
| Smart Evidence Extraction (SEE) | Purpose-built GenAI module extracting table and full-text evidence into forms with evidence linking and human-in-the-loop auditability. | `ai/extraction` + `workflows/extraction/evidence.py` | `[doc SRC-003]`, `[doc SRC-004]` |
| Smart Chat / Agentic AI | Conversational LLM over validated repository evidence; supports connecting external LLMs via Model Context Protocol (MCP). | `ai/rag.py` snapshot-locked GraphRAG Q&A | `[doc SRC-003]` |
| Datarama | DistillerSR's cross-level query, filtering (`jmespath`, `data_filter_query`), saved report, and bulk JSON/Curator import engine (`/datarama/query`, `/import`). | `SCR-13` Reporting + `workflows/reporting/exporting.py` | `[doc SRC-005]` |
| CuratorCR | Add-on cross-review literature evidence repository enabling validation, tagging, and data/PDF reuse across projects (`curator-repositories`). | Partial (`paper_aliases` cross-stage reuse within 1 DB only) | `[doc SRC-001]`, `[doc SRC-005]` |
| LitConnect | Automated alerting integration (EBSCO, OVID, PubMed) continuously importing newly matching records into living reviews (`Research Project+`). | `discovery.py` + `snowball.py` (manual/scheduled local query) | `[doc SRC-001]` |
