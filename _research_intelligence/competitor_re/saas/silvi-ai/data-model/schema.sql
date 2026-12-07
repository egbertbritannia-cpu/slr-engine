-- Clean-room inferred relational schema for Silvi AI behavior
-- Evidence: [doc SRC-002], [doc SRC-005]..[doc SRC-012], [doc SRC-015]; [inf] Q-001, Q-004
CREATE TABLE users (
  id TEXT PRIMARY KEY,
  first_name TEXT NOT NULL,
  last_name TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  plan_tier TEXT NOT NULL DEFAULT 'basic',
  deleted_at TEXT
);

CREATE TABLE projects (
  id TEXT PRIMARY KEY,
  owner_id TEXT NOT NULL REFERENCES users(id),
  title TEXT NOT NULL,
  description TEXT,
  blinding_config_json TEXT,
  rob_framework TEXT
);

CREATE TABLE studies (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  source_db TEXT,
  title TEXT NOT NULL,
  abstract TEXT,
  doi TEXT,
  pdf_path TEXT,
  duplicate_group_id TEXT
);

CREATE TABLE exclusion_criteria (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  label TEXT NOT NULL,
  ai_prompt TEXT
);

CREATE TABLE screening_decisions (
  id TEXT PRIMARY KEY,
  study_id TEXT NOT NULL REFERENCES studies(id) ON DELETE CASCADE,
  user_id TEXT REFERENCES users(id),
  source_kind TEXT NOT NULL CHECK (source_kind IN ('human', 'ai_suggestion')),
  decision TEXT NOT NULL CHECK (decision IN ('include', 'exclude')),
  criterion_id TEXT REFERENCES exclusion_criteria(id),
  assigned_to_user_id TEXT REFERENCES users(id)
);

CREATE TABLE extraction_tags (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  tag_type TEXT NOT NULL CHECK (tag_type IN ('text', 'numeric', 'category')),
  color TEXT NOT NULL,
  ai_description TEXT
);

CREATE TABLE extracted_values (
  id TEXT PRIMARY KEY,
  study_id TEXT NOT NULL REFERENCES studies(id) ON DELETE CASCADE,
  tag_id TEXT NOT NULL REFERENCES extraction_tags(id) ON DELETE CASCADE,
  value TEXT NOT NULL,
  pdf_anchor_json TEXT,
  provenance_status TEXT NOT NULL CHECK (provenance_status IN ('ai_pending', 'approved'))
);

CREATE TABLE critical_appraisals (
  id TEXT PRIMARY KEY,
  study_id TEXT NOT NULL REFERENCES studies(id) ON DELETE CASCADE,
  framework TEXT NOT NULL CHECK (framework IN ('RoB2', 'AMSTAR2', 'NOS')),
  signaling_answers_json TEXT NOT NULL,
  overall_judgement TEXT NOT NULL,
  is_approved INTEGER NOT NULL DEFAULT 0
);
