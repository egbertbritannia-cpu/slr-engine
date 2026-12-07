# C-004 Datarama Query & Export Engine

## Purpose
Flexible query, JMESPath filter, and multi-format export builder (`DataramaRequest`) operating across forms, versions, conflicts, and aggregated projects. `[doc SRC-005]`

## Behavior
- Exposes 57 filter/display toggles (`data_filter_query`, `jmespath`, `consensus_filter`, `disagreements`, `show_evidence`, `show_previous_versions`, `show_labels`, `only_drafts`, `aggregate_projects`). `[doc SRC-005]`
- Can export cleaned evidence back to Level 1 (`export_to_l1`, `l1_path`) or CuratorCR repositories (`cur_export_options`, `repository`). `[doc SRC-005]`

## Used By
- `S-006`, `S-007`

## Not tested
- Execution timeouts and pagination caps on large cross-project `DataramaRequest` queries (`Q-003`).
