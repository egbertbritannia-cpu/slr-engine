-- Inferred clean-room SQLite/SQL DDL for Rayyan L4 model (`[doc SRC-005]`, `[inf] Q-003`)
CREATE TABLE reviews (
  id INTEGER PRIMARY KEY,
  title TEXT NOT NULL,
  description TEXT,
  is_blind INTEGER NOT NULL DEFAULT 0,
  archived INTEGER NOT NULL DEFAULT 0,
  plan_tier TEXT NOT NULL DEFAULT 'free'
);

CREATE TABLE searches (
  id INTEGER PRIMARY KEY,
  review_id INTEGER NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
  s3_key TEXT NOT NULL,
  original_filename TEXT NOT NULL
);

CREATE TABLE articles (
  id INTEGER PRIMARY KEY,
  review_id INTEGER NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  abstract TEXT,
  duplicate_action INTEGER,
  relevance_rating REAL
);

CREATE TABLE stages (
  id INTEGER PRIMARY KEY,
  review_id INTEGER NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  phase TEXT NOT NULL,
  type TEXT NOT NULL
);

CREATE TABLE customizations (
  id INTEGER PRIMARY KEY,
  article_id INTEGER NOT NULL REFERENCES articles(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL,
  stage_id INTEGER REFERENCES stages(id) ON DELETE CASCADE,
  scope TEXT,
  key TEXT NOT NULL,
  value TEXT NOT NULL
);

CREATE TABLE fulltexts (
  id INTEGER PRIMARY KEY,
  article_id INTEGER NOT NULL REFERENCES articles(id) ON DELETE CASCADE,
  file_key TEXT NOT NULL,
  size_bytes INTEGER NOT NULL,
  metadata_signature TEXT
);

CREATE TABLE criteria (
  id INTEGER PRIMARY KEY,
  review_id INTEGER NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
  criterion_json TEXT NOT NULL,
  ai_model_name TEXT,
  screener_status TEXT
);
