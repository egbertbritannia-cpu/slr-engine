# S-007 Datarama Reporting & PRISMA Generator

Enterprise reporting engine supporting saved report templates, JMESPath expressions, custom column formatting, version history, and PRISMA flow diagrams (`[doc SRC-003]`, `[doc SRC-005]`).

## Visible Controls
- Saved Reports selector (`GET/POST /projects/{id}/reports/datarama`, `GET /datarama/savedreports`) `[doc SRC-005]`
- `DataramaRequest` filter builder (`data_filter_query`, `jmespath`, `article_levels`, `article_states`, `has_attachments`, `consensus_filter`, `audited`, `show_evidence`, `show_previous_versions`, `show_completion_time`) `[doc SRC-005]`
- Format & email scheduler (`report_format`, `email_report_option`, `export_to_l1`, `cur_export_options` CuratorCR push) `[doc SRC-003]`, `[doc SRC-005]`
- Standard PRISMA flow diagram & Reviewer Activity Reports `[doc SRC-003]`

## Uses Components
- `C-004`

## Not tested
- Exact supported `report_format` enum strings (`Excel`, `CSV`, `JSON`, etc.) outside authenticated UI (`Q-003`).
