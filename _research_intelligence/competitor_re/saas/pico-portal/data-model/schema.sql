-- Clean-room inferred relational schema for PICO Portal behavior
-- Evidence: [doc SRC-005]..[doc SRC-011]; [inf] Q-001, Q-003
CREATE TABLE users (
  id TEXT PRIMARY KEY,
  email TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  plan_tier TEXT NOT NULL DEFAULT 'free'
);

CREATE TABLE projects (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  description TEXT,
  search_criteria TEXT,
  stage_workflows_json TEXT NOT NULL,
  preferences_json TEXT NOT NULL
);

CREATE TABLE upload_batches (
  id INTEGER PRIMARY KEY,
  project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  source_format TEXT NOT NULL,
  file_name TEXT NOT NULL,
  record_count INTEGER NOT NULL DEFAULT 0,
  status TEXT NOT NULL
);

CREATE TABLE citations (
  cite_id INTEGER PRIMARY KEY,
  project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  batch_id INTEGER NOT NULL REFERENCES upload_batches(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  abstract TEXT,
  doi TEXT,
  arctic_score REAL,
  dup_cluster_id INTEGER,
  triage_label TEXT,
  pdf_blob_url TEXT
);

CREATE TABLE screening_decisions (
  id INTEGER PRIMARY KEY,
  cite_id INTEGER NOT NULL REFERENCES citations(cite_id) ON DELETE CASCADE,
  user_id TEXT NOT NULL REFERENCES users(id),
  stage TEXT NOT NULL CHECK (stage IN ('abstract', 'full_text')),
  vote TEXT NOT NULL CHECK (vote IN ('yes', 'maybe', 'exclude')),
  exclude_reason TEXT,
  is_final_consensus INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE assessment_questions (
  id INTEGER PRIMARY KEY,
  project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  module TEXT NOT NULL CHECK (module IN ('rob', 'extraction')),
  domain_name TEXT NOT NULL DEFAULT 'Default',
  set_name TEXT,
  question_type TEXT NOT NULL,
  is_required INTEGER NOT NULL DEFAULT 0,
  ai_query_enabled INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE assessment_answers (
  id INTEGER PRIMARY KEY,
  cite_id INTEGER NOT NULL REFERENCES citations(cite_id) ON DELETE CASCADE,
  question_id INTEGER NOT NULL REFERENCES assessment_questions(id) ON DELETE CASCADE,
  tab_name TEXT,
  user_id TEXT REFERENCES users(id),
  answer_value TEXT,
  notes TEXT,
  is_completed INTEGER NOT NULL DEFAULT 0
);
