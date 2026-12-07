# Phase 9 — Independent Technical, ML, Statistical & Reproducibility Audit

## 1. Software Engineering, Security, Scale & ML Remediations (`[RESOLVED 2026-12-06]`)

All 18 actionable engineering findings from the harness-driven `ponytail-audit` (`docs/superpowers/plans/2026-12-06-quality-audit-remediation.md`) have been remediated and verified with deterministic unit/integration tests:

| Audit # | Legacy ID | Location | Resolution & Regression Gate |
|---|---|---|---|
| **#1** | **BUG-01** | `src/slr_engine/workflows/screening/v2.py` | Added `V2_CHUNK_OVERLAP = 250` (`_chunk_offsets`) and updated `v2_summary` so `"UNKNOWN"` chunks on unrelated pages no longer block `"NO"` on exclusions when `not has_invalid` and $\ge 1$ chunk verified `"NO"`. Verified in `tests/integration/ai/test_ai_roles.py`. |
| **#2** | — | `src/slr_engine/workflows/search/source_adapters.py`, `src/slr_engine/core/worker.py` | Allowed retries on `status in ("pending", "incomplete")`, enqueued `next_cursor` pages automatically, and increased `RetryLater` (`429`) budget to `max_retries = 8` in `worker.py`. Verified in `tests/unit/core/test_worker_and_backup_fixes.py`. |
| **#3** | — | `src/slr_engine/workflows/review/stages.py`, `src/slr_engine/ui/app.py` | Extracted `retry_workflow_job(db, job)` resuming `snowball_page` batches via `set_citation_paused(..., False)`. Verified in `tests/unit/core/test_worker_and_backup_fixes.py`. |
| **#4** | — | `src/slr_engine/workflows/screening/screening.py` | Hardened `propose_v1` with `urllib.parse.urlsplit` rejecting `user@host` credential confusion, query/fragment/path smuggling, and non-loopback hosts. Verified in `tests/integration/test_acceptance_core.py`. |
| **#5** | — | `src/slr_engine/core/backup.py` | Wrapped SQLite handles in `closing(...)` and removed partial destination files on failed `restore()`. Verified in `tests/unit/core/test_worker_and_backup_fixes.py`. |
| **#6** | — | `src/slr_engine/ai/active_learning.py`, `src/slr_engine/core/jobs.py`, `src/slr_engine/ui/app.py` | Replaced 17k per-paper SQL alias lookups with a single `paper_aliases` map, short-circuited cached `ai_queue_orders` before loading metadata or refitting TF-IDF/LR, and capped UI job listing to `limit=300`. Verified in `tests/integration/ai/test_ai_active_learning.py` & `tests/integration/core/test_scale.py`. |
| **#7** | **BUG-04** | `src/slr_engine/ai/evidence_graph.py` | Replaced $O(N^2)$ `combinations` with `_candidate_pairs(..., max_neighbors=8)` skipping intra-paper pairs and ranking cross-paper pairs by cosine/Jaccard similarity. Verified in `tests/integration/ai/test_ai_graph.py`. |
| **#8** | **BUG-02** | `src/slr_engine/workflows/review/stages.py`, `src/slr_engine/workflows/reporting/quality.py` | Standardized `readiness()` to `>= review["created_at"]` and added `+1 microsecond` monotonic guard in `record_review`. Verified in `tests/unit/core/test_quality_and_fts_fixes.py`. |
| **#9** | **BUG-08** | `v2.py`, `screening.py`, `automation.py`, `extraction.py`, `critic.py`, `synthesis.py`, `evidence_graph.py`, `protocol.py` | Added `"think": False` across all structured `/api/generate` Ollama calls. |
| **#10** | — | `src/slr_engine/ai/active_learning.py`, `src/slr_engine/ai/evaluation/ai_evaluation.py` | Enabled `LogisticRegression(random_state=42, class_weight="balanced")` and normalized `extraction_accuracy` (`casefold` + whitespace collapse across any valid chunk proposal). |
| **#11** | **BUG-03** | `src/slr_engine/ai/retrieval.py` | Updated `hybrid_search_details` to query persistent `ai_passage_fts` directly when indexed, falling back to `:memory:` FTS5 only when unindexed. Verified in `tests/unit/core/test_quality_and_fts_fixes.py`. |
| **#12** | — | `tests/support/processes.py` | Added `(ROOT / "tmp").resolve()` to `allowed_roots` for isolated Windows `--basetemp tmp/...` runs. |
| **#13** | **BUG-06** | `tests/integration/ai/test_ai_live_ollama.py` | Defaulted `SLR_OLLAMA_BASE_URL` via `os.environ.get(..., "http://127.0.0.1:11434")`. |
| **#14** | — | `src/slr_engine/workflows/reporting/quality.py` | Enforced SWT302 RBL-2 `GAP` rules (`verified_solved_evidence_ids` requires `Tin cậy in ("cao", "vừa")` + `numeric_result_verified`; `"Nền yếu"` warning surfaced when all gap-supporting papers are low-confidence). Verified in `tests/unit/core/test_quality_and_fts_fixes.py`. |
| **#15** | — | `src/slr_engine/ui/app.py` | Split 595-line `render_stage` into focused per-screen functions (`_render_overview_stage` .. `_render_export_stage`) preserving 100% widget labels, keys, and E2E behavior. |
| **#16** | **BUG-07a** | `pyproject.toml` | Removed unused direct dependency `pdfplumber`. |
| **#17** | **BUG-07b** | `src/slr_engine/workflows/extraction/documents.py`, `src/slr_engine/core/backup.py` | Reused original PDF binary in `transcribe_page` without copying per page and remapped transcribed chains via `document_transcriptions` in `backup.restore()`. Verified in `tests/unit/core/test_boolean_and_transcription_fixes.py`. |
| **#18** | **BUG-05** | `src/slr_engine/workflows/search/boolean_ast.py` | Replaced dead `self.peek() == _Token("RPAREN", ")", 0)` check with `self.peek().kind == "RPAREN"` across `OR`/`AND`/`NOT`. Verified in `tests/unit/core/test_boolean_and_transcription_fixes.py`. |

## 2. Frozen Historical Artifacts & Open Methodological Boundaries (`[OPEN / BY DESIGN]`)

1. **BUG-09 (`artifacts/test-runs/20261205/acceptance-scripts.zip`)**: Preserved read-only as a frozen historical test-run archive per workspace guardrails; future evaluation scripts must live under `scripts/` or `.agents/skills/slr-ai-evaluation/` and import `slr_engine.{workflows,ai}.*`.
2. **GraphRAG Scope Ceiling (`src/slr_engine/ai/rag.py`)**: Intentionally restricts retrieval to passages overlapping human-approved evidence cells to uphold the human-gated provenance contract (`AGENTS.md` §4).
3. **Human Gold Dataset & Statistical Inference (`EXP-07`)**: `EXP-05` relied on heuristic year filtering and AI-vs-AI $\kappa$; executing a pre-locked multi-reviewer human holdout benchmark with bootstrap 95% CIs remains the primary research milestone in `_research_intelligence/NEXT_ACTIONS.md`.
