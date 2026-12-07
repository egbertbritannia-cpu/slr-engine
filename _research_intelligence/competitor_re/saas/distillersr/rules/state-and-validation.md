# Business Rules: State & Validation (DistillerSR)

### R-001 Tiered Project, User & Module Gating
- **Given** an academic or commercial DistillerSR subscription `[doc SRC-001]`
- **When** creating projects or enabling LitConnect, JSON import/export, RightFind, SSO, AI Classifiers, or API Integration
- **Then** quotas and modules are enforced by tier: Student (`3` users, `1` project), Faculty (`1` user, `5` projects), Research Project (`5` users, `5` projects, +LitConnect), Departmental (`20-45` projects, +JSON/RightFind/Folders), Institutional (`80-150` projects, +SSO/Classifiers/API) `[doc SRC-001]`.

### R-002 Form Response Validation & Draft State
- **Given** a `LevelForm` rendered from `ResponseSetSubmissionTemplate` `[doc SRC-005]`
- **When** a reviewer submits responses (`save_draft`, `auto_submit`, `mandatory`)
- **Then** questions marked `mandatory=true` block final non-draft submission until answered, while `save_draft` permits incomplete work-in-progress saves (`is_draft=true`) `[doc SRC-005]`.

### R-003 Multi-Reviewer Agreement & Disagreement Routing
- **Given** a `Level` configured via `LevelSettings` `[doc SRC-005]`
- **When** fewer than `users_to_process` reviewers submit or their `inclusion_status` values diverge from `agreement_level`
- **Then** the reference transitions to conflict state (`disagreement_result`) unless `bypass_final_reviewer` overrides adjudication `[doc SRC-005]`.

### R-004 Continuous & Sampling Quality Control (QC)
- **Given** `enable_qc` or `enable_continuous_qc` enabled on a `Level` `[doc SRC-005]`
- **When** screening/extraction responses are submitted
- **Then** a subset (or continuous stream) of included/excluded items is routed to `qc_select_response` verification and stamped with `audited` status in Datarama `[doc SRC-005]`.

### R-005 Hierarchical Repeatable Form & Answer Option Rules
- **Given** a `LevelForm` with `parent_form_id`, `is_repeatable`, and `allow_clone` `[doc SRC-005]`
- **When** extracting multiple arms, outcomes, or study cohorts per reference
- **Then** repeatable child forms bind to their parent form instance and map each answer option (`ResponseSetSubmissionTemplateAnswerOption`) to an `inclusion_status` `[doc SRC-005]`.

### R-006 Lapsed Subscription Forward-Compatibility Disclaimer (>60 Days)
- **Given** DistillerSR Terms of Service Section 3.2 & Section 3.4 `[doc SRC-004]`
- **When** a customer subscription expires or lapses for more than `60` days
- **Then** Vendor stops automatic project upgrades and does not guarantee forward compatibility of prior projects upon resubscription; Trial/POC data may also be deleted on expiry (`Sec 2`) `[doc SRC-004]`.

### R-007 Datarama JMESPath & Historical Version Filtering
- **Given** a `DataramaRequest` sent to `/datarama/query` `[doc SRC-005]`
- **When** `show_previous_versions`, `only_drafts`, `disagreements`, or `most_recent_by_key` are toggled
- **Then** the query engine filters historical edit versions and projects outputs through `jmespath` / `data_filter_query` before export `[doc SRC-005]`.
