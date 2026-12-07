-- Inferred relational schema for CADIMA v3.0 (MySQL / SQLite clean-room approximation)
-- Evidence: [doc SRC-002], [doc SRC-004], [doc SRC-006], [doc SRC-007]; [inf] Q-002, Q-007
CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  lastname TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  terms_accepted_at TEXT NOT NULL
);

CREATE TABLE evidence_syntheses (
  id INTEGER PRIMARY KEY,
  title TEXT NOT NULL,
  synthesis_type TEXT NOT NULL CHECK (synthesis_type IN ('systematic_review', 'systematic_map')),
  question_type TEXT NOT NULL CHECK (question_type IN ('PICO', 'PIT', 'PO')),
  coordinator_id INTEGER NOT NULL REFERENCES users(id),
  status TEXT NOT NULL DEFAULT 'in_progress',
  is_public INTEGER NOT NULL DEFAULT 0,
  updated_at TEXT NOT NULL
);

CREATE TABLE search_string_batches (
  id INTEGER PRIMARY KEY,
  synthesis_id INTEGER NOT NULL REFERENCES evidence_syntheses(id) ON DELETE CASCADE,
  source_name TEXT NOT NULL,
  search_string TEXT NOT NULL,
  ris_filename TEXT,
  is_selected INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE reference_records (
  id INTEGER PRIMARY KEY,
  synthesis_id INTEGER NOT NULL REFERENCES evidence_syntheses(id) ON DELETE CASCADE,
  search_batch_id INTEGER NOT NULL REFERENCES search_string_batches(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  abstract TEXT,
  doi TEXT,
  pdf_path TEXT,
  dedup_status TEXT NOT NULL DEFAULT 'unique'
);

CREATE TABLE screening_ratings (
  id INTEGER PRIMARY KEY,
  record_id INTEGER NOT NULL REFERENCES reference_records(id) ON DELETE CASCADE,
  reviewer_id INTEGER NOT NULL REFERENCES users(id),
  stage TEXT NOT NULL CHECK (stage IN ('kappa_pilot', 'title', 'abstract', 'full_text')),
  decision TEXT NOT NULL CHECK (decision IN ('include', 'exclude')),
  exclusion_reason TEXT,
  is_conflict INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE studies (
  id INTEGER PRIMARY KEY,
  record_id INTEGER NOT NULL REFERENCES reference_records(id) ON DELETE RESTRICT,
  study_label TEXT NOT NULL
);

CREATE TABLE extraction_and_appraisal (
  id INTEGER PRIMARY KEY,
  study_id INTEGER NOT NULL REFERENCES studies(id) ON DELETE CASCADE,
  column_name TEXT NOT NULL,
  extracted_value TEXT,
  informs_appraisal INTEGER NOT NULL DEFAULT 0,
  appraisal_judgement TEXT
);
