# Complete Codebase Map & Execution Flows (`[VERIFIED]`)

## 1. Layered Module Inventory (`63` `src` `.py` = `10,386` LOC)

- **Entrypoints**:
  - UI: `streamlit run src/slr_engine/ui/app.py` (launched via `scripts/start.ps1#L12`).
  - Worker: `python -m slr_engine.core.worker` (`src/slr_engine/core/worker.py#L138-L155`, launched via `scripts/start.ps1#L8`).
- **`src/slr_engine/core/` (`10` files, `1,490` LOC)**:
  - Foundational hub (`store.py` has highest fan-in = `37` internal importers; `endpoints.py` = `6`; `jobs.py` = `14`; `ollama.py` = `10`).
  - Zero upward imports except `worker.py` (`fan-out = 13`), which lazily dispatches jobs into `workflows/*` and `ai/*`.
- **`src/slr_engine/workflows/` (`26` files, `5,068` LOC)**:
  - `protocol.py` (`382` LOC), `search/` (`boolean_ast.py`, `source_adapters.py`, `discovery.py`, `dedup.py`, `snowball.py`), `screening/` (`screening.py`, `automation.py`, `v2.py`, `crosscheck.py`), `extraction/` (`documents.py`, `evidence.py`, `extraction.py`), `synthesis/` (`rubric.py`, `synthesis.py`), `review/` (`stages.py`, `review_notes.py`, `team_import.py`), `reporting/` (`snapshot.py`, `quality.py`, `exporting.py`).
- **`src/slr_engine/ai/` (`13` files, `1,648` LOC)**:
  - `active_learning.py`, `retrieval.py`, `reranking.py`, `evidence_graph.py`, `rag.py`, `agents/` (`agent_runs.py`, `critic.py`), `evaluation/` (`evaluation_sets.py`, `retrieval_evaluation.py`, `ai_evaluation.py`).
- **`src/slr_engine/ui/` (`11` `.py` = `2,180` LOC + `styles.css` = `81` LOC)**:
  - `app.py` (`713` LOC, `fan-out = 21`), `panels.py` (`1,004` LOC, `fan-out = 23`), `mac/` (`screens.py` `654` LOC rendering `SCR-00`..`SCR-13`, `shell.py`, `components.py`, `header.py`, `context.py`, `theme.py`).

## 2. End-to-End Execution Trace (UI Action $\rightarrow$ Worker $\rightarrow$ Official Export)

1. User clicks action in `ui/mac/screens.py` or `ui/panels.py` $\rightarrow$ calls workflow starter (e.g., `automation.start_v1_run` or `rag.start_rag_question`), inserting `queued` row(s) in `jobs` (`core/jobs.py`).
2. `core/worker.py:run_one_job` atomically claims oldest leased job (`300s`), acquires any `resource_leases`, invokes `OllamaClient` (`core/ollama.py`) or HTTPS source adapter, validates JSON/verbatim quotes, writes proposal to `ai_*` tables (or `ai_invalid_outputs`), and marks job `completed` (or retries up to `3` attempts with exponential backoff).
3. Reviewer inspects proposals in `SCR-04`/`SCR-05`/`SCR-07`/`SCR-10` and explicitly approves/edits $\rightarrow$ writes official rows (`screening_decisions`, `evidence_values`, `claims`) verified by `evidence.verify_quote`.
4. `reporting/snapshot.py:create_snapshot` freezes canonical JSON + `SHA-256` $\rightarrow$ `reporting/exporting.py:export_bundle` verifies `quality.readiness()` and writes deterministic `.zip` + `manifest.json`.
