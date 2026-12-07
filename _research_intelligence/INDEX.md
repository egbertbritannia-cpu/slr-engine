# SLR-Engine Persistent Research Intelligence (`_research_intelligence/`)

> **Central Entry Point for Autonomous & Human-in-the-Loop Sessions**
> - **Baseline Git Commit**: `d059531662c7e4ac0d782ba038185417c16a2ac4` (`main`, 19 commits ahead of `origin/main`)
> - **Workspace Coverage**: `196 / 196` (`100.0%`) in-scope files read & verified (`29,973` excluded with documented reasons out of `30,169` total workspace files)
> - **Staleness Detection**: Run `.\.venv\Scripts\python.exe _research_intelligence/checkpoints/check_staleness.py` before relying on cached summaries. Any exit code `!= 0` lists modified/deleted files whose entries in `FILE_KNOWLEDGE_INDEX.jsonl` and `SYMBOL_INDEX.jsonl` must be refreshed.

## 1. Progressive Disclosure Loading Guide (Load Only What Your Task Needs)

| Agent Task / Goal | Load First (Minimal Context) | Load Second (Detailed Evidence) |
|---|---|---|
| **Session Orientation / Triage** | `PROJECT_OVERVIEW.md`, `RESEARCH_STATE.json`, `NEXT_ACTIONS.md` | `BLOCKERS.md`, `DECISION_LOG.md` |
| **Bug Fixing / Feature Engineering** | `CODEBASE_MAP.md`, `QUALITY_AUDIT.md` | `DEPENDENCY_GRAPH.json`, `SYMBOL_INDEX.jsonl`, `FILE_KNOWLEDGE_INDEX.jsonl` |
| **SLR / SWT302 Coursework Logic** | `METHODOLOGY_MAP.md`, `RESEARCH_QUESTIONS.md` | `CLAIM_EVIDENCE_MATRIX.csv`, `references/coursework/week7_full_content.md` |
| **AI / RAG / Active Learning / Eval** | `ARCHITECTURE.md`, `EXPERIMENT_REGISTRY.json`, `RESULTS_REGISTRY.json` | `DATASET_REGISTRY.json`, `QUALITY_AUDIT.md` |
| **Audit / Coverage / Handoff** | `COVERAGE_REPORT.md`, `READING_STATE.json` | `FILE_MANIFEST.jsonl`, `HARNESS_CAPABILITY_MAP.md`, `checkpoints/` |

## 2. Executive Truth Snapshot (`[VERIFIED]`)

- **What `slr-engine` Is**: A local-first Windows Systematic Literature Review (SLR) workbench in Python `3.11.16`, SQLite `WAL` (`PRAGMA user_version = 19`, `79` relational tables + `1` persistent write-only FTS5 table + `1` transient `:memory:` FTS5 table), Streamlit `1.68.0` (`14` Classic Mac System 7 screens `SCR-00`..`SCR-13`), scikit-learn TF-IDF/LR active learning, BM25 + `nomic-embed-text` RRF retrieval, and local Ollama (`qwen3.5:4b`) role-separated assistants. It contains **no custom neural training code** and **no LaTeX/PDF academic manuscript**.
- **What Works**: `87 / 87` offline unit, integration (`17,000`-paper scale, `SIGKILL` worker crash recovery, `v18->v19` migration), and Playwright E2E tests pass (`artifacts/test-runs/20261206/main-merge-tests.log`).
- **Critical Scientific Finding (`EXP-06`)**: On `3` real Cultural Heritage VQA PDFs (`160` passages), live `qwen3.5:4b` GraphRAG achieved **`claim_support = 0.20` (`1 / 5` claims semantically supported)** despite `5 / 5` passing JSON schema and verbatim quote-substring checks (`artifacts/test-runs/20261205/real-rag-quality.json`).
- **Critical Unmeasured Gap (`EXP-07`)**: Real-corpus holdout AI quality (`retain_recall`, `recall@k`, `MRR`, `extraction_accuracy`, `active_recall_at_budget`) is **unmeasured** (`completion-audit.json`); all `1.0` AI benchmark numbers in `measured-workflow-report.json` come from `N=6` synthetic fixtures with `FakeOllamaHandler`.
