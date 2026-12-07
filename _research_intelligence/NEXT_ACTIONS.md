# Prioritized Recommended Next Actions

## Completed Engineering Remediations (`[DONE 2026-12-06]`)
- **Workspace Harness Standardization (`docs/superpowers/plans/2026-12-06-harness-architecture-standardization.md`)**: Root `AGENTS.md`, `.agents/rules/git-and-workspace-safety.md`, 4 focused skills under `.agents/skills/`, `verify_harness.py`, orphan gitlink cleanup, and `_external_harnesses/` archival.
- **Full Quality Audit Remediation (`docs/superpowers/plans/2026-12-06-quality-audit-remediation.md`)**: All 18 findings (`#1`–`#18`) across V2 multi-page exclusion/overlap, `propose_v1` SSRF hardening, Semantic Scholar retry + `429` backoff, `snowball_page` UI retry, `backup.restore` handle/cleanup + transcription remapping, 17k Active Learning cache + `class_weight="balanced"`, top-$k$ `evidence_graph` filtering, persistent `ai_passage_fts` querying, `>=` review freshness alignment, SWT302 `GAP` verification rules, `think=False` across Ollama JSON endpoints, `ui/app.py` screen decomposition, and `pdfplumber` removal.

## Priority 1 — Execute Real-Corpus Pre-Locked Holdout Benchmark (`EXP-07`)
1. **Human Gold Dataset & Inter-Annotator Agreement**: Have $\ge 2$ independent human reviewers screen a `50`–`100` paper corpus (`>= 12` OA PDFs) and double-extract a `20%` subset (`>= 3` papers) to measure true human Cohen's $\kappa$ and cell disagreement rates.
2. **Pre-Locked `ai_evaluation_sets` & Model Ablation**: Lock `train`/`replay`/`holdout` splits before running `evaluate_snapshot`, and report all 12 AI metrics with bootstrap 95% confidence intervals across `qwen3.5:4b` vs `8B`/`14B` local Ollama models (following `.agents/skills/slr-ai-evaluation/SKILL.md`).

## Priority 2 — Optional Research Extensions
3. **Uncertainty/Diversity Exploration in Active Learning**: Benchmark hybrid uncertainty + `P(INCLUDE)` sampling (`0.8 * score + 0.2 * entropy`) against pure `class_weight="balanced"` exploitation on `EXP-07` WSS@95.
4. **Passage-Level Full-Text Exploratory RAG Mode**: Evaluate an explicitly labeled exploratory (non-exportable) full-PDF retrieval mode alongside the strict human-evidence-locked GraphRAG pipeline.
