---
name: slr-ai-evaluation
description: >-
  Improve slr-engine AI subsystems (V1/V2 screening, active learning, hybrid retrieval, reranking,
  evidence graph, GraphRAG) and execute leak-free pre-locked ai_evaluation_sets benchmarks with Ollama.
---

# SLR-Engine AI Engineering & Pre-Locked Evaluation Runbook

Use this skill when modifying `src/slr_engine/ai/` or AI-assisted screening/extraction/synthesis prompts, or when running real-corpus benchmarks (`EXP-07`).

## 1. Strict Scientific & Anti-Leakage Invariants

1. **Freeze Before Inference**: Lock disjoint `train`, `replay`, and `holdout` splits via `src/slr_engine/ai/evaluation/evaluation_sets.py` *before* queuing measured AI runs. `src/slr_engine/ai/evaluation/ai_evaluation.py` rejects runs created before `eval_set.created_at`.
2. **Holdout Isolation**: `src/slr_engine/ai/active_learning.py` must exclude locked `holdout` paper IDs from model fitting. Never tune prompts or thresholds on `holdout` papers.
3. **Never Confuse Synthetic with Real Quality**: `tests/integration/ai/test_ai_measured_workflow.py` (`FakeOllamaHandler`, `N=6`) validates harness mechanics only (`quality_scope="synthetic_only"`). Real quality claims require human-labeled papers and live Ollama runs.
4. **Syntactic Quote Check != Semantic Entailment**: Real-corpus pilot `EXP-06` (`artifacts/test-runs/20261205/real-rag-quality.json`) showed `qwen3.5:4b` passed 5/5 verbatim quote checks while achieving `0.20` (`1/5`) semantic `claim_support`. Keep human approval mandatory before promoting GraphRAG claims.

## 2. Local Ollama & Model Engineering Rules

- **Endpoint Configuration**: Respect `SLR_OLLAMA_BASE_URL` (default `http://127.0.0.1:11434`, validated by `src/slr_engine/core/endpoints.py`). Fix hardcoded port `11435` in `tests/integration/ai/test_ai_live_ollama.py` before running live tests.
- **Reasoning-Mode Suppression**: Pass `think=False` and `options={"temperature": 0}` consistently across JSON-output Ollama calls (`src/slr_engine/workflows/screening/automation.py`, `src/slr_engine/workflows/screening/v2.py`, `src/slr_engine/workflows/extraction/extraction.py`, `src/slr_engine/ai/agents/critic.py`, `src/slr_engine/workflows/synthesis/synthesis.py`, `src/slr_engine/ai/evidence_graph.py`) as already done in `src/slr_engine/ai/rag.py` and `src/slr_engine/ai/reranking.py`.
- **Known ML Improvements to Target**:
  - Active learning (`src/slr_engine/ai/active_learning.py`): address 90%+ `EXCLUDE` imbalance via `class_weight="balanced"` and evaluate uncertainty mixing vs `UUIDv4` baseline.
  - Evidence graph scaling (`src/slr_engine/ai/evidence_graph.py`): pre-filter `combinations(passages, 2)` by embedding top-$k$ similarity to avoid $O(N^2)$ Ollama jobs.
  - Retrieval indexing (`src/slr_engine/ai/retrieval.py`): use persistent `ai_passage_fts` instead of rebuilding `:memory:` FTS5 per query.
  - Statistical reporting: pair real-corpus `EXP-07` metrics with 95% bootstrap CIs and human inter-annotator Cohen's $\kappa$.
