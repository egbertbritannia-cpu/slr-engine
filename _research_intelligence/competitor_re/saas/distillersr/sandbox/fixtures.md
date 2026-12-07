# Fixtures: DistillerSR

All fixture representations derive strictly from DistillerSR's public OpenAPI v1.5.0 schema definitions (`[doc SRC-005]`):
- **Level & Form Config Fixture**: `LevelSettings` (`agreement_level`, `disagreement_result`, `enable_qc`, `enable_continuous_qc`, `enable_rerank`, `smart_pico_highlighting`, `ai_evidence`, `ai_suggestions`) and `LevelFormSettings` (`parent_form_id`, `is_repeatable`, `daisy_exclude_old_levels`, `daisy_submit_response`). `[doc SRC-005]`
- **Tag & Reference Fixture**: `Reference` (`id`, `refid`, `author`, `title`, `abstract`, `level`) and `TagResponse` (`distiller_reference_created_date`, `Abstract`, `Database`, `ISSN`, `Journal`, `Volume`, `Year`). `[doc SRC-005]`
- **Datarama Query Fixture**: `DataramaRequest` (`57` query/export options including `jmespath`, `data_filter_query`, `consensus_filter`, `show_evidence`, `disagreements`, `aggregate_projects`). `[doc SRC-005]`
