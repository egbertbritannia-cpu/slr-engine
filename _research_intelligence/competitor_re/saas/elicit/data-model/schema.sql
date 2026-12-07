-- Logical relational projection of Elicit API v2.0.0 schemas [doc SRC-003]

CREATE TABLE projects (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  goal TEXT NOT NULL,
  role TEXT NOT NULL CHECK (role IN ('owner', 'writer', 'reader')),
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  url TEXT NOT NULL
);

CREATE TABLE sessions (
  session_id TEXT PRIMARY KEY,
  type TEXT NOT NULL CHECK (type IN ('systematic_review', 'report', 'agent')),
  project_id TEXT REFERENCES projects(id),
  status TEXT NOT NULL CHECK (status IN ('processing', 'pausedForInsufficientQuota', 'completed', 'failed', 'unknown')),
  execution_stage TEXT CHECK (execution_stage IN ('gathering_sources', 'screening_abstract', 'screening_fulltext', 'extracting_data', 'generating_report', 'done')),
  source TEXT CHECK (source IN ('user', 'api', 'mcp', 'agent_session')),
  is_public INTEGER NOT NULL DEFAULT 0,
  exports_status TEXT CHECK (exports_status IN ('ready', 'generating', 'unavailable')),
  created_at TEXT NOT NULL,
  url TEXT NOT NULL
);

CREATE TABLE library_sources (
  id TEXT PRIMARY KEY,
  elicit_id TEXT,
  doi TEXT,
  title TEXT,
  year INTEGER,
  venue TEXT,
  abstract TEXT,
  full_text_status TEXT NOT NULL CHECK (full_text_status IN ('pending', 'available', 'unavailable')),
  role TEXT NOT NULL CHECK (role IN ('writer', 'reader')),
  deleted_at TEXT, -- 30-day soft-delete trash [doc SRC-022]
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE library_collections (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  description TEXT NOT NULL,
  role TEXT NOT NULL CHECK (role IN ('owner', 'writer', 'reader')),
  kind TEXT NOT NULL CHECK (kind IN ('personal', 'group')),
  shared_via TEXT CHECK (shared_via IN ('direct', 'organization')),
  source_count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE routines (
  id TEXT PRIMARY KEY,
  session_id TEXT NOT NULL REFERENCES sessions(session_id),
  name TEXT NOT NULL,
  instruction TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('active', 'paused')),
  pause_reason TEXT,
  removed_at TEXT,
  removed_reason TEXT CHECK (removed_reason IN ('user', 'session_removed', 'session_deleted')),
  schedule_json TEXT NOT NULL,
  owner_notification_level TEXT NOT NULL CHECK (owner_notification_level IN ('all_runs', 'output_or_attention', 'attention_only', 'none')),
  connector_access INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE agent_artifacts (
  artifact_id TEXT PRIMARY KEY,
  session_id TEXT NOT NULL REFERENCES sessions(session_id),
  kind TEXT NOT NULL CHECK (kind IN ('agent-saved-file', 'agent-delivered-file', 'prose-export', 'presentation-export', 'figure-export', 'report-asset', 'report-citation')),
  format TEXT,
  filename TEXT NOT NULL,
  content_type TEXT,
  size_bytes INTEGER,
  created_at TEXT
);
