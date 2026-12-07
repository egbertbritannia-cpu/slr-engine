-- Inferred clean-room SQLite/SQL DDL derived from DistillerSR OpenAPI v1.5.0 (`[doc SRC-005]`)
CREATE TABLE projects (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  plan_tier TEXT NOT NULL DEFAULT 'student'
);

CREATE TABLE levels (
  id INTEGER PRIMARY KEY,
  project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  type TEXT NOT NULL,
  agreement_level TEXT,
  disagreement_result TEXT,
  users_to_process INTEGER NOT NULL DEFAULT 1,
  enable_qc INTEGER NOT NULL DEFAULT 0,
  enable_continuous_qc INTEGER NOT NULL DEFAULT 0,
  enable_rerank INTEGER NOT NULL DEFAULT 0,
  smart_pico_highlighting INTEGER NOT NULL DEFAULT 0,
  ai_evidence INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE level_forms (
  form_id INTEGER PRIMARY KEY,
  level_id INTEGER NOT NULL REFERENCES levels(id) ON DELETE CASCADE,
  parent_form_id INTEGER REFERENCES level_forms(form_id),
  is_repeatable INTEGER NOT NULL DEFAULT 0,
  display_order INTEGER NOT NULL DEFAULT 0,
  allow_clone INTEGER NOT NULL DEFAULT 0,
  auto_submit INTEGER NOT NULL DEFAULT 0,
  daisy_submit_response INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE distiller_references (
  refid INTEGER PRIMARY KEY,
  project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  author TEXT,
  title TEXT NOT NULL,
  abstract TEXT,
  level INTEGER DEFAULT 1,
  tags_json TEXT NOT NULL DEFAULT '{}'
);

CREATE TABLE questions (
  question_id INTEGER PRIMARY KEY,
  form_id INTEGER NOT NULL REFERENCES level_forms(form_id) ON DELETE CASCADE,
  question_text TEXT NOT NULL,
  question_type TEXT NOT NULL,
  mandatory INTEGER NOT NULL DEFAULT 0,
  available_answers_json TEXT NOT NULL DEFAULT '[]'
);

CREATE TABLE response_sets (
  id INTEGER PRIMARY KEY,
  refid INTEGER NOT NULL REFERENCES distiller_references(refid) ON DELETE CASCADE,
  form_id INTEGER NOT NULL REFERENCES level_forms(form_id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL,
  submitted_at TEXT,
  is_draft INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE datarama_reports (
  id INTEGER PRIMARY KEY,
  project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  report_format TEXT,
  jmespath TEXT,
  consensus_filter TEXT
);
