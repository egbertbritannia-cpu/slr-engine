# SLR-Engine Agent Guide (`AGENTS.md`)

`slr-engine` is a local-first Windows Systematic Literature Review (SLR) workbench in Python `3.11`, SQLite `WAL` (`PRAGMA user_version = 19`, 79 relational tables), Streamlit Classic Macintosh System 7 UI (`SCR-00`..`SCR-13`), and local Ollama (`qwen3.5:4b`, `nomic-embed-text`).

## 1. Persistent Memory First (Progressive Disclosure)

- Before scanning the whole repository, start from `_research_intelligence/INDEX.md`.
- Load only what the task needs: `_research_intelligence/CODEBASE_MAP.md` & `_research_intelligence/QUALITY_AUDIT.md` (bug fixes), `_research_intelligence/ARCHITECTURE.md` & `_research_intelligence/EXPERIMENT_REGISTRY.json` (AI/eval), `_research_intelligence/METHODOLOGY_MAP.md` (PRISMA/SWT302).
- Verify index freshness before trusting cached summaries: `.\.venv\Scripts\python.exe _research_intelligence/checkpoints/check_staleness.py`.

## 2. Architecture & Layer Boundaries

- `src/slr_engine/core/`: SQLite store (`src/slr_engine/core/store.py`), 79-table schema (`src/slr_engine/core/schema.py`), lease-based job queue (`src/slr_engine/core/jobs.py`), background worker entrypoint (`src/slr_engine/core/worker.py`, 13 job kinds), SSRF/loopback guard (`src/slr_engine/core/endpoints.py`), Ollama HTTP client (`src/slr_engine/core/ollama.py`).
- `src/slr_engine/workflows/`: Deterministic SLR domain modules (`protocol.py`, `search/`, `screening/`, `extraction/`, `synthesis/`, `review/`, `reporting/`).
- `src/slr_engine/ai/`: Active learning, hybrid BM25+cosine RRF retrieval, reranking, evidence graph, snapshot-locked GraphRAG, critic, and pre-locked evaluation (`src/slr_engine/ai/evaluation/`).
- `src/slr_engine/ui/`: Streamlit entrypoint (`src/slr_engine/ui/app.py`), operational drawers (`src/slr_engine/ui/panels.py`), and Classic Mac shell (`src/slr_engine/ui/mac/screens.py`).
- Layer rule: `core/` does not import `workflows/`, `ai/`, or `ui/` except lazy job dispatch in `src/slr_engine/core/worker.py`. Legacy `slr_engine.workflow.*` namespace is removed; never reintroduce it.

## 3. Exact Windows Commands

Always use the repository virtual environment `.\.venv\Scripts\python.exe` (never global Python) and `-p no:cacheprovider` with a fresh `tmp/` basetemp:

```powershell
$env:PYTHONPATH = (Resolve-Path "src").Path
$bt = Join-Path (Resolve-Path "tmp").Path ("pytest-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest tests/unit -p no:cacheprovider --basetemp $bt -v
.\.venv\Scripts\python.exe -m pytest -m "not live" -p no:cacheprovider --basetemp $bt
.\.venv\Scripts\python.exe .agents/skills/slr-dev-verify/scripts/verify_harness.py
```

For full Playwright E2E, packaging (`scripts/package.ps1`), or live Ollama runs, load `.agents/skills/slr-dev-verify/SKILL.md` or `.agents/skills/slr-ai-evaluation/SKILL.md`.

## 4. Non-Negotiable Domain & AI Invariants

- **Human-Gated AI Separation**: AI outputs write strictly to `ai_*` proposal tables; never write unapproved AI output into `screening_decisions`, `evidence_values`, or `claims`.
- **Verbatim Provenance**: Non-`N/A` evidence values and V1/V2 AI assessments must pass normalized substring verification (`src/slr_engine/workflows/extraction/evidence.py`).
- **Cryptographic Locking**: Canonical JSON `SHA-256` locks on `protocol_versions`, `snapshots`, and `ai_evaluation_sets` must remain deterministic and tamper-evident.
- **Backward Compatibility**: Any schema migration in `src/slr_engine/core/schema.py` must continue opening `tests/fixtures/slr/compatibility/ai17-workspace.zip` (`tests/integration/core/test_repository_compatibility.py`).
- **Offline Classic Mac UI**: Zero CDN/external network requests and strict HTML/Markdown escaping (`docs/screen-spec.md`, `tests/e2e/test_mac_shell.py`).

## 5. Do-Not-Touch & Workspace Guardrails

- Follow `.agents/rules/git-and-workspace-safety.md`: NEVER run `git commit`, `git push`, `git reset --hard`, `git clean`, or `git add .` without explicit user instruction.
- Never modify `dist/`, `artifacts/test-runs/20261205/`, `.pytest_cache` ACLs, or `.venv/worktrees/`.
- Never point tests or smoke runs at `%USERPROFILE%\SLR-Engine`; always isolate `SLR_ENGINE_DATA` under `tmp/`.
- Archived external repos and legacy skills live in `_external_harnesses/` (ignored by Git and search); consult them only when explicitly comparing against external systems.
