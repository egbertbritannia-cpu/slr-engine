-- Inferred clean-room behavioral schema for Covidence (L4 documentation-derived)
CREATE TABLE reviews (
  id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  screeners_required INTEGER NOT NULL DEFAULT 2,
  extraction_tool TEXT NOT NULL DEFAULT 'extraction_2',
  rct_auto_exclude INTEGER NOT NULL DEFAULT 0,
  plan_tier TEXT NOT NULL DEFAULT 'trial'
);
CREATE TABLE import_batches (
  id TEXT PRIMARY KEY,
  review_id TEXT NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
  format TEXT NOT NULL,
  is_snowballed INTEGER NOT NULL DEFAULT 0,
  imported_count INTEGER NOT NULL DEFAULT 0,
  duplicates_removed INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE studies (
  id TEXT PRIMARY KEY,
  review_id TEXT NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
  study_label TEXT NOT NULL,
  extraction_status TEXT NOT NULL DEFAULT 'not_started'
);
CREATE TABLE references_tbl (
  id TEXT PRIMARY KEY,
  study_id TEXT REFERENCES studies(id) ON DELETE SET NULL,
  import_batch_id TEXT NOT NULL REFERENCES import_batches(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  abstract TEXT,
  doi TEXT,
  stage TEXT NOT NULL,
  rct_tag TEXT,
  pdf_attachment_key TEXT
);
CREATE TABLE exclusion_reasons (
  id TEXT PRIMARY KEY,
  review_id TEXT NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
  label TEXT NOT NULL,
  sort_order INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE screening_votes (
  id TEXT PRIMARY KEY,
  reference_id TEXT NOT NULL REFERENCES references_tbl(id) ON DELETE CASCADE,
  reviewer_id TEXT NOT NULL,
  stage TEXT NOT NULL,
  vote TEXT NOT NULL,
  exclusion_reason_id TEXT REFERENCES exclusion_reasons(id)
);
CREATE TABLE extraction_records (
  id TEXT PRIMARY KEY,
  study_id TEXT NOT NULL REFERENCES studies(id) ON DELETE CASCADE,
  reviewer_id TEXT,
  role TEXT NOT NULL,
  form_payload_json TEXT NOT NULL,
  ai_quotes_json TEXT
);
