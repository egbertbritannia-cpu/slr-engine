-- Clean-room inferred relational schema for Laser AI (L4 doc-reconstructed)
CREATE TABLE organizations (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    default_ris_mapping TEXT NOT NULL DEFAULT '{}',
    default_project_settings TEXT NOT NULL DEFAULT '{}',
    role_overrides TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL
);

CREATE TABLE org_members (
    id TEXT PRIMARY KEY,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    email TEXT NOT NULL UNIQUE,
    org_role TEXT NOT NULL CHECK (org_role IN ('owner','administrator','library_manager','data_manager','member'))
);

CREATE TABLE projects (
    id TEXT PRIMARY KEY,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    folder_id TEXT,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    stages_config TEXT NOT NULL DEFAULT '{}'
);

CREATE TABLE project_members (
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    user_id TEXT NOT NULL REFERENCES org_members(id) ON DELETE CASCADE,
    project_role TEXT NOT NULL CHECK (project_role IN ('manager','senior_researcher','researcher','librarian','visitor')),
    can_claim_tasks INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (project_id, user_id)
);

CREATE TABLE reference_batches (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    record_count INTEGER NOT NULL DEFAULT 0,
    is_distributed INTEGER NOT NULL DEFAULT 0,
    uploaded_at TEXT NOT NULL
);

CREATE TABLE reference_records (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    batch_id TEXT NOT NULL REFERENCES reference_batches(id) ON DELETE RESTRICT,
    title TEXT,
    authors TEXT,
    doi TEXT,
    journal TEXT,
    volume TEXT,
    pages TEXT,
    abstract TEXT,
    dedup_status TEXT NOT NULL DEFAULT 'unique' CHECK (dedup_status IN ('unique','primary','duplicate')),
    cluster_id TEXT,
    ai_generated_ref INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE duplicate_clusters (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    primary_reference_id TEXT NOT NULL REFERENCES reference_records(id),
    min_pair_score REAL NOT NULL,
    confidence_bucket TEXT NOT NULL CHECK (confidence_bucket IN ('very_high','high','medium','low_mixed')),
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','confirmed','split')),
    locked_by_user_id TEXT
);

CREATE TABLE screening_instructions (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    stage TEXT NOT NULL CHECK (stage IN ('tiab','full_text')),
    version INTEGER NOT NULL DEFAULT 1,
    status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','approved')),
    narrative_criteria TEXT NOT NULL,
    decision_questions_json TEXT NOT NULL DEFAULT '[]',
    exclusion_hierarchy_json TEXT NOT NULL DEFAULT '[]'
);

CREATE TABLE screening_decisions (
    id TEXT PRIMARY KEY,
    reference_id TEXT NOT NULL REFERENCES reference_records(id) ON DELETE CASCADE,
    stage TEXT NOT NULL CHECK (stage IN ('tiab','full_text')),
    reviewer_id TEXT REFERENCES org_members(id),
    decision TEXT CHECK (decision IN ('include','exclude','postpone')),
    exclusion_reason_id TEXT,
    ai_suggested_decision TEXT,
    ai_question_answers_json TEXT,
    is_sent INTEGER NOT NULL DEFAULT 0,
    conflict_state TEXT NOT NULL DEFAULT 'none'
);

CREATE TABLE pdf_attachments (
    id TEXT PRIMARY KEY,
    reference_id TEXT REFERENCES reference_records(id) ON DELETE CASCADE,
    filename TEXT NOT NULL,
    page_count INTEGER NOT NULL,
    is_image_only INTEGER NOT NULL DEFAULT 0,
    match_method TEXT NOT NULL CHECK (match_method IN ('auto_filename','manual')),
    storage_uri TEXT NOT NULL
);

CREATE TABLE controlled_vocabularies (
    id TEXT PRIMARY KEY,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    terms_tree_json TEXT NOT NULL DEFAULT '[]'
);

CREATE TABLE data_extraction_forms (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    version INTEGER NOT NULL DEFAULT 1,
    status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','active','archived')),
    schema_tree_json TEXT NOT NULL DEFAULT '{}'
);

CREATE TABLE extracted_entries (
    id TEXT PRIMARY KEY,
    reference_id TEXT NOT NULL REFERENCES reference_records(id) ON DELETE CASCADE,
    form_version_id TEXT NOT NULL REFERENCES data_extraction_forms(id),
    field_id TEXT NOT NULL,
    subsection_instance_id TEXT,
    value_text TEXT,
    vocabulary_term_id TEXT,
    pdf_span_anchor_json TEXT,
    ai_suggestion_status TEXT NOT NULL DEFAULT 'manual',
    qa_status TEXT NOT NULL DEFAULT 'pending'
);

CREATE TABLE reports (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    is_template INTEGER NOT NULL DEFAULT 0,
    chapters_json TEXT NOT NULL DEFAULT '[]',
    active_section_lock_user_id TEXT
);
