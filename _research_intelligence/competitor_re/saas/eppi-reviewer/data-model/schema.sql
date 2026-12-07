-- Clean-room behavioral SQLite schema inferred solely from public EPPI-Reviewer docs & V6.18.x release notes (`[doc SRC-001]`..`[doc SRC-005]`)
-- Strictly original clean-room model (zero code/SQL copied from FSL-1.1-MIT ER4 repository).
CREATE TABLE review_subscriptions (
  id INTEGER PRIMARY KEY,
  title TEXT NOT NULL,
  is_shareable INTEGER NOT NULL DEFAULT 0,
  subscription_status TEXT NOT NULL DEFAULT 'trial',
  expires_at TEXT
);

CREATE TABLE reference_items (
  id INTEGER PRIMARY KEY,
  review_id INTEGER NOT NULL REFERENCES review_subscriptions(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  abstract TEXT,
  source_name TEXT,
  duplicate_group_id INTEGER
);

CREATE TABLE coding_tools (
  id INTEGER PRIMARY KEY,
  review_id INTEGER NOT NULL REFERENCES review_subscriptions(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  tool_category TEXT NOT NULL DEFAULT 'standard',
  entry_mode TEXT NOT NULL DEFAULT 'single'
);

CREATE TABLE code_nodes (
  id INTEGER PRIMARY KEY,
  tool_id INTEGER NOT NULL REFERENCES coding_tools(id) ON DELETE CASCADE,
  parent_code_id INTEGER REFERENCES code_nodes(id),
  label TEXT NOT NULL,
  code_type TEXT NOT NULL DEFAULT 'selectable',
  is_radio INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE item_codings (
  id INTEGER PRIMARY KEY,
  item_id INTEGER NOT NULL REFERENCES reference_items(id) ON DELETE CASCADE,
  code_id INTEGER NOT NULL REFERENCES code_nodes(id) ON DELETE CASCADE,
  coder_id INTEGER NOT NULL,
  pdf_excerpt TEXT,
  numeric_value REAL,
  is_completed INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE work_assignments (
  id INTEGER PRIMARY KEY,
  review_id INTEGER NOT NULL REFERENCES review_subscriptions(id) ON DELETE CASCADE,
  assigned_user_id INTEGER NOT NULL,
  group_name TEXT NOT NULL,
  item_count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE ml_llm_runs (
  id INTEGER PRIMARY KEY,
  review_id INTEGER NOT NULL REFERENCES review_subscriptions(id) ON DELETE CASCADE,
  engine_type TEXT NOT NULL,
  model_name TEXT,
  stopping_metric REAL
);
