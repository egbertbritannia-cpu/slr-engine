# Coverage

Values: `todo`, `partial`, `done`, `blocked`, `n/a`. The work queue is this table, top to bottom.

| Feature | Anatomy | States | Interactions | Rules | Data | Network | Keyboard and a11y | Persistence | Design | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| F-001 | partial | partial | partial | done | done | done | blocked | partial | blocked | OpenAPI `/bibliographic-formats`, `/datarama/import` (`SRC-001`, `SRC-005`) |
| F-002 | partial | partial | partial | partial | partial | blocked | blocked | partial | blocked | LitConnect EBSCO/OVID/PubMed alerts (`SRC-001`) |
| F-003 | partial | partial | partial | partial | partial | blocked | blocked | partial | blocked | Dedup + Reference Allocation Filters (`SRC-010`) |
| F-004 | partial | partial | partial | done | done | done | blocked | partial | blocked | OpenAPI `LevelSettings` & `LevelFormSettings` (`SRC-005`) |
| F-005 | partial | partial | partial | done | done | done | blocked | partial | blocked | `smart_pico_highlighting`, `smart_ae_highlighting` (`SRC-005`) |
| F-006 | partial | partial | partial | done | done | done | blocked | partial | blocked | `enable_qc`, `enable_continuous_qc`, `disagreement_result` (`SRC-005`) |
| F-007 | partial | partial | partial | done | done | done | blocked | partial | blocked | `enable_rerank` prioritization (`SRC-003`, `SRC-005`) |
| F-008 | partial | partial | partial | done | done | done | blocked | partial | blocked | Smart Screening & DAISY flags in `LevelFormSettings` (`SRC-003`, `SRC-005`) |
| F-009 | partial | partial | partial | partial | blocked | blocked | blocked | partial | blocked | AI Classifier Manager (`SRC-001`, `SRC-003`) |
| F-010 | partial | partial | partial | done | done | done | blocked | partial | blocked | `display_doi`, `display_ccc`, RightFind, Unpaywall, `/attachments` (`SRC-001`, `SRC-005`) |
| F-011 | partial | partial | partial | done | done | done | blocked | partial | blocked | Hierarchical `parent_form_id`, `is_repeatable` forms (`SRC-005`) |
| F-012 | partial | partial | partial | done | done | done | blocked | partial | blocked | Smart Evidence Extraction (`SEE`) & `ai_evidence` (`SRC-003`, `SRC-005`) |
| F-013 | partial | partial | partial | partial | partial | blocked | blocked | partial | blocked | Ready-made RoB templates (`SRC-003`) |
| F-014 | partial | partial | partial | done | done | done | blocked | partial | blocked | Datarama 57-field `DataramaRequest` + `jmespath` (`SRC-005`) |
| F-015 | partial | partial | partial | partial | done | done | blocked | partial | blocked | CuratorCR `/curator-repositories` & Smart Chat MCP (`SRC-003`, `SRC-005`) |
| F-016 | blocked | partial | partial | done | done | done | blocked | partial | blocked | OpenAPI v1.5.0 34 paths (`SRC-001`, `SRC-005`) |
