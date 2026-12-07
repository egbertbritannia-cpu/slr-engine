-- Logical relational projection of SciSpace public product & API model [doc SRC-002] [doc SRC-008]

CREATE TABLE subscription_ledgers (
  account_id TEXT PRIMARY KEY,
  plan_tier TEXT NOT NULL CHECK (plan_tier IN ('free', 'premium', 'advanced', 'max', 'enterprise')),
  billing_cycle TEXT NOT NULL CHECK (billing_cycle IN ('monthly', 'annual')),
  auto_renew INTEGER NOT NULL DEFAULT 1,
  monthly_credit_limit INTEGER NOT NULL,
  credits_remaining INTEGER NOT NULL,
  purchased_at TEXT NOT NULL,
  canceled_at TEXT
);

CREATE TABLE indexed_papers (
  paper_id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  abstract TEXT,
  doi TEXT,
  full_text_pdf_url TEXT,
  open_access INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE knowledge_folders (
  folder_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  workspace_id TEXT NOT NULL,
  visibility TEXT NOT NULL CHECK (visibility IN ('private', 'team'))
);

CREATE TABLE copilot_documents (
  doc_id TEXT PRIMARY KEY,
  folder_id TEXT REFERENCES knowledge_folders(folder_id),
  filename TEXT NOT NULL,
  source_type TEXT NOT NULL CHECK (source_type IN ('upload', 'oa_url', 'library_proxy')),
  language TEXT NOT NULL DEFAULT 'en'
);

CREATE TABLE agent_task_runs (
  task_id TEXT PRIMARY KEY,
  account_id TEXT NOT NULL REFERENCES subscription_ledgers(account_id),
  agent_type TEXT NOT NULL,
  model_tier TEXT NOT NULL CHECK (model_tier IN ('Lite', 'Pro', 'Expert', 'Max Thinking')),
  status TEXT NOT NULL CHECK (status IN ('running', 'completed', 'stalled', 'failed')),
  credits_consumed REAL NOT NULL DEFAULT 0,
  api_cost_usd REAL
);
