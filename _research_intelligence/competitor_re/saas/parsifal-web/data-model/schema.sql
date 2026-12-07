-- Clean-room inferred schema for Parsifal web SaaS behavior (NOT copied from source)
-- Evidence: [doc SRC-004], [doc SRC-005], [doc SRC-006], [doc SRC-007], [doc SRC-009]
CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  username TEXT NOT NULL UNIQUE,
  email TEXT NOT NULL UNIQUE
);

CREATE TABLE reviews (
  id INTEGER PRIMARY KEY,
  owner_id INTEGER NOT NULL REFERENCES users(id),
  title TEXT NOT NULL,
  objective TEXT,
  picoc_json TEXT,
  search_string TEXT,
  qa_cutoff_score REAL
);

CREATE TABLE articles (
  id INTEGER PRIMARY KEY,
  review_id INTEGER NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
  source_name TEXT NOT NULL,
  bibtex_key TEXT,
  title TEXT NOT NULL,
  year INTEGER,
  doi TEXT,
  url TEXT,
  status TEXT NOT NULL DEFAULT 'unclassified',
  selection_criterion TEXT
);

CREATE TABLE quality_questions (
  id INTEGER PRIMARY KEY,
  review_id INTEGER NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
  description TEXT NOT NULL,
  sort_order INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE data_extraction_fields (
  id INTEGER PRIMARY KEY,
  review_id INTEGER NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  field_type TEXT NOT NULL,
  predefined_values TEXT
);

CREATE TABLE data_extractions (
  id INTEGER PRIMARY KEY,
  article_id INTEGER NOT NULL REFERENCES articles(id) ON DELETE CASCADE,
  field_id INTEGER NOT NULL REFERENCES data_extraction_fields(id) ON DELETE CASCADE,
  value TEXT,
  is_done INTEGER NOT NULL DEFAULT 0,
  UNIQUE (article_id, field_id)
);
