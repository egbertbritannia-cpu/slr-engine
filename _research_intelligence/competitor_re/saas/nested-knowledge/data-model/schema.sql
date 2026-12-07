-- Clean-room inferred relational schema for Nested Knowledge (L4 doc-reconstructed)
CREATE TABLE organizations (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    embase_api_key TEXT,
    embase_institutional_token TEXT,
    rightfind_connected INTEGER NOT NULL DEFAULT 0,
    full_text_rights_enforced INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE nests (
    id TEXT PRIMARY KEY,
    owner_org_id TEXT REFERENCES organizations(id),
    research_question TEXT,
    visibility TEXT NOT NULL DEFAULT 'private' CHECK (visibility IN ('public','private','protected')),
    screening_mode TEXT NOT NULL DEFAULT 'standard' CHECK (screening_mode IN ('standard','dual','two_pass','dual_two_pass','criteria_based')),
    smart_tags_enabled INTEGER NOT NULL DEFAULT 1,
    ma_extraction_enabled INTEGER NOT NULL DEFAULT 0,
    appraisal_systems_json TEXT NOT NULL DEFAULT '[]',
    pinned_version_id TEXT
);

CREATE TABLE nest_versions (
    id TEXT PRIMARY KEY,
    nest_id TEXT NOT NULL REFERENCES nests(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    captured_at TEXT NOT NULL,
    total_records INTEGER NOT NULL DEFAULT 0,
    included_records INTEGER NOT NULL DEFAULT 0,
    is_synthesis_pinned INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE literature_searches (
    id TEXT PRIMARY KEY,
    nest_id TEXT NOT NULL REFERENCES nests(id) ON DELETE CASCADE,
    source_type TEXT NOT NULL CHECK (source_type IN ('api_search','file_import','bibliomine','manual')),
    search_engine TEXT NOT NULL,
    query_string TEXT NOT NULL,
    date_filter_json TEXT,
    schedule_cron TEXT,
    notify_admins INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE studies (
    id TEXT PRIMARY KEY,
    nest_id TEXT NOT NULL REFERENCES nests(id) ON DELETE CASCADE,
    title TEXT,
    abstract TEXT,
    doi TEXT,
    pmid TEXT,
    pmcid TEXT,
    issn TEXT,
    origin_kind TEXT NOT NULL DEFAULT 'search' CHECK (origin_kind IN ('search','expert_addition','bibliomine')),
    dedup_queue_type TEXT CHECK (dedup_queue_type IN ('duplicate','match')),
    inclusion_probability REAL,
    full_text_status TEXT NOT NULL DEFAULT 'none'
);

CREATE TABLE screening_decisions (
    id TEXT PRIMARY KEY,
    study_id TEXT NOT NULL REFERENCES studies(id) ON DELETE CASCADE,
    pass TEXT NOT NULL CHECK (pass IN ('abstract','full_text')),
    reviewer_type TEXT NOT NULL CHECK (reviewer_type IN ('human','robot_screener','smart_screener','adjudicator')),
    reviewer_id TEXT,
    decision TEXT NOT NULL CHECK (decision IN ('advance','include','exclude')),
    exclusion_reason_id TEXT,
    criteria_answers_json TEXT,
    is_adjudicated INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE tag_nodes (
    id TEXT PRIMARY KEY,
    nest_id TEXT NOT NULL REFERENCES nests(id) ON DELETE CASCADE,
    parent_tag_id TEXT REFERENCES tag_nodes(id),
    name TEXT NOT NULL,
    node_kind TEXT NOT NULL DEFAULT 'standard' CHECK (node_kind IN ('standard','intervention','data_element')),
    question_type TEXT CHECK (question_type IN ('single_apply','single_select','multiple_select')),
    hidden_in_synthesis INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE ma_values (
    id TEXT PRIMARY KEY,
    study_id TEXT NOT NULL REFERENCES studies(id) ON DELETE CASCADE,
    intervention_tag_id TEXT NOT NULL REFERENCES tag_nodes(id),
    data_element_id TEXT NOT NULL REFERENCES tag_nodes(id),
    variable_type TEXT NOT NULL CHECK (variable_type IN ('continuous','dichotomous','categorical')),
    element_role TEXT NOT NULL DEFAULT 'outcome' CHECK (element_role IN ('baseline','outcome')),
    value_payload_json TEXT NOT NULL,
    source_table_ref TEXT,
    mode TEXT NOT NULL DEFAULT 'single' CHECK (mode IN ('single','dual','smae'))
);

CREATE TABLE critical_appraisals (
    id TEXT PRIMARY KEY,
    study_id TEXT NOT NULL REFERENCES studies(id) ON DELETE CASCADE,
    system TEXT NOT NULL,
    scope TEXT NOT NULL DEFAULT 'entire_study' CHECK (scope IN ('entire_study','outcome')),
    outcome_id TEXT,
    item_judgments_json TEXT NOT NULL DEFAULT '{}',
    sca_suggested INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE usage_rights (
    id TEXT PRIMARY KEY,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    tier TEXT NOT NULL CHECK (tier IN ('abstract_engine','full_text_issn')),
    target_key TEXT NOT NULL,
    origin TEXT NOT NULL DEFAULT 'manual' CHECK (origin IN ('manual','rightfind')),
    ai_ml_use TEXT NOT NULL DEFAULT 'unrestricted' CHECK (ai_ml_use IN ('unrestricted','grant','deny','unknown')),
    print_right TEXT NOT NULL DEFAULT 'unknown',
    digital_use TEXT NOT NULL DEFAULT 'unknown',
    reactive_share TEXT NOT NULL DEFAULT 'unknown'
);
