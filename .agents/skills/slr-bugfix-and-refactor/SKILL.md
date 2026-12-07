---
name: slr-bugfix-and-refactor
description: >-
  Safely diagnose, fix, and refactor bugs in slr-engine using the persistent symbol/dependency indices,
  regression TDD with FakeOllamaHandler, schema backward-compatibility checks, and memory hash synchronization.
---

# SLR-Engine Bugfix & Refactoring Runbook

Use this skill when fixing audited defects or refactoring modules inside `src/slr_engine/`.

## 1. Pre-Edit Impact Check (Zero Guesswork)

1. Read `_research_intelligence/QUALITY_AUDIT.md` and `_research_intelligence/NEXT_ACTIONS.md` to confirm root cause, priority, and known interactions.
2. Check every caller before editing any shared function by inspecting `_research_intelligence/DEPENDENCY_GRAPH.json` and `_research_intelligence/SYMBOL_INDEX.jsonl`.
3. Verify layer boundaries: `src/slr_engine/core/` must stay independent of `workflows/`, `ai/`, and `ui/` (except lazy handlers inside `src/slr_engine/core/worker.py`).

## 2. Priority Known Technical Backlog Reference

- **P0 Multi-page V2 aggregation**: `src/slr_engine/workflows/screening/v2.py` (`v2_summary` currently requires every chunk of every page to answer `"NO"` on exclusions; `CHUNK_SIZE = 3500` has zero overlap).
- **P0 Stage staleness inequality**: Align `>=` in `src/slr_engine/workflows/review/stages.py` with `>` in `src/slr_engine/workflows/reporting/quality.py` and pin with a same-timestamp test.
- **P0 Dead index & small defects**: Query persistent `ai_passage_fts` in `src/slr_engine/ai/retrieval.py` (or drop redundant writes); fix dead `_Token("RPAREN", ")", 0)` check in `src/slr_engine/workflows/search/boolean_ast.py`; remove unused `pdfplumber` from `pyproject.toml`; stop duplicating full PDF binaries per manually transcribed page in `src/slr_engine/workflows/extraction/documents.py`.

## 3. TDD & Compatibility Gate

1. Write a minimal failing regression test in `tests/unit/` or `tests/integration/` using `tests/support/fake_services.py` (never require live network or Ollama for deterministic unit/integration tests).
2. Implement the smallest complete root-cause fix preserving existing signatures, job kinds, payload formats, and error handling.
3. If `src/slr_engine/core/schema.py` or `src/slr_engine/core/store.py` changes, run `tests/integration/core/test_repository_compatibility.py` and `tests/integration/core/test_recovery.py`.
4. After green tests, sync updated SHA-256 entries in `_research_intelligence/FILE_MANIFEST.jsonl` and `_research_intelligence/FILE_KNOWLEDGE_INDEX.jsonl` so `_research_intelligence/checkpoints/check_staleness.py` exits `0`.
