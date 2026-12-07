# Recon: DistillerSR

## Product Overview & Positioning
DistillerSR (`https://www.distillersr.com`, DistillerSR Inc., Ottawa, Canada, formerly Evidence Partners) is the flagship enterprise and regulatory-grade systematic review platform serving 250+ life-sciences, medical device, pharma, and government organizations (`[doc SRC-002]`, `[doc SRC-003]`). Unlike lightweight screening tools, DistillerSR emphasizes regulatory auditability (**SOC 2 Type II**, **FDA 21 CFR Part 11**, **EU Annex 11**, **NIST AI principles**) and full-lifecycle configurability (`[doc SRC-003]`).

## Pricing & Packaging Gates
1. **Student ($19.95/mo, 3 subscriptions for 1)**: 3 users, 1 project; includes AI-Powered Screening (reordering + exclusion double-check), DOI.org auto PDF, Unpaywall plugin; excludes LitConnect, JSON import/export, RightFind, API, AI Classifiers, CuratorCR (`[doc SRC-001]`).
2. **Faculty ($94/mo billed annually)**: 1 user, 5 projects (`[doc SRC-001]`).
3. **Research Project ($194/mo billed annually)**: 1 faculty + 4 students, 5 projects; unlocks **DistillerSR LitConnect** auto-alerts (`[doc SRC-001]`).
4. **Departmental (Custom quote)**: 20-45 projects; adds JSON Import/Export, RightFind & Article Galaxy integration, Multiple Account Admins, Project Folders, optional **CuratorCR** add-on (`[doc SRC-001]`).
5. **Institutional (Custom quote)** & **Corporate/Government (Custom quote)**: 80-150 projects; unlocks **SSO**, internal e-library links, Cross-Project Tasks, **AI Classifier Manager**, and **DistillerSR API Integration** (`[doc SRC-001]`, `[doc SRC-002]`).

## Architectural Signals from OpenAPI 3.1.0 (`v1.5.0`)
Inspecting the live public OpenAPI YAML (`https://v1serv-prod.evidencepartners.com/api/v1/openapi`, `[doc SRC-005]`) reveals DistillerSR's internal domain architecture:
- **Level + LevelForm Matrix**: Reviews are partitioned into sequential **Levels** (`LevelSettings` controls `users_to_process`, `agreement_level`, `disagreement_result`, `enable_qc`, `enable_continuous_qc`, `bypass_final_reviewer`, `enable_rerank`, `smart_pico_highlighting`, `smart_ae_highlighting`, `ai_evidence`, `ai_suggestions`), and each Level attaches ordered or hierarchical **Forms** (`LevelFormSettings` supports `parent_form_id`, `is_repeatable`, `auto_submit`, `randomize_title`, `allow_clone`) (`[doc SRC-005]`).
- **DAISY Automation Flags**: `LevelFormSettings` exposes `daisy_exclude_old_levels`, `daisy_submit_response`, `fully_automated_form_attachment`, and `fully_automated_form_reference`, confirming autonomous AI form-submission modes (`[doc SRC-005]`).
- **Datarama Universal Query & Export Engine**: `/datarama/query`, `/datarama/import`, and `/projects/{id}/reports/datarama` accept `DataramaRequest` with 57 parameters including `jmespath` projection, `data_filter_query`, `disagreements`, `consensus_filter`, `show_evidence`, `show_previous_versions`, and `aggregate_projects` (`[doc SRC-005]`).
- **Paged REST Headers (`ep-api-paging`)**: Reference & status endpoints return `total_count`, `count_on_page`, and custom `ep-api-paging` metadata (`[doc SRC-005]`).
- **Agentic MCP & CuratorCR**: Product docs confirm Smart Chat supports external LLMs via **Model Context Protocol (MCP)** (`[doc SRC-003]`), and projects can mount `curator-repositories` for validated evidence reuse (`[doc SRC-001]`, `[doc SRC-005]`).
