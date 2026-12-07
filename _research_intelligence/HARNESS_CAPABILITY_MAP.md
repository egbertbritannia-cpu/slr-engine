# Phase 2 & Post-Standardization — Workspace Harness Capability Map (`[VERIFIED]`)

## 1. Standardized 3-Tier Workspace Harness Architecture (Active)

Implemented on `2026-12-06` per `docs/superpowers/plans/2026-12-06-harness-architecture-standardization.md` and enforced continuously by `tests/unit/core/test_harness_layout.py`:

| Tier | Path | Scope & Purpose | Verification Gate |
|---|---|---|---|
| **Tier 1 — Always-On Guide** | `AGENTS.md` | Root agent router (`<= 110` lines, `< 8 KB`): progressive-disclosure pointer to `_research_intelligence/INDEX.md`, layer boundaries, exact Windows `.venv` commands, domain/AI invariants, and Do-Not-Touch guardrails. | `verify_harness.py` (`agents_md:`, `path:`) |
| **Tier 1 — Mandatory Safety Rule** | `.agents/rules/git-and-workspace-safety.md` | Forbids automatic `git commit`, `git push`, `git reset --hard`, `git clean`, `git add .`; enforces isolated `SLR_ENGINE_DATA` under `tmp/` and preserves frozen `dist/` & `artifacts/test-runs/20261205/`. | `verify_harness.py` (`agents_md:`) |
| **Tier 2 — Dev Verification Skill** | `.agents/skills/slr-dev-verify/SKILL.md` + `scripts/verify_harness.py` | Windows pytest/Playwright/packaging runbook + deterministic harness integrity & staleness verifier. | `tests/unit/core/test_harness_layout.py` |
| **Tier 2 — Bugfix & Refactor Skill** | `.agents/skills/slr-bugfix-and-refactor/SKILL.md` | Safe bugfix workflow backed by `SYMBOL_INDEX.jsonl`, `DEPENDENCY_GRAPH.json`, `FakeOllamaHandler` TDD, and `ai17-workspace.zip` compatibility checks. | `verify_harness.py` (`skill:`, `path:`) |
| **Tier 2 — AI & Evaluation Skill** | `.agents/skills/slr-ai-evaluation/SKILL.md` | Guardrailed AI upgrade runbook (V1/V2, active learning, RRF retrieval, GraphRAG, `think=False`) and leak-free pre-locked `ai_evaluation_sets` (`EXP-07`). | `verify_harness.py` (`skill:`, `path:`) |
| **Tier 2 — PRISMA/SWT302 & UI Skill** | `.agents/skills/slr-prisma-swt302/SKILL.md` | Normative PRISMA 2020 + SWT302 W7 (`P1`–`P5`, `Tin cậy`, blind $\kappa$, `GAP-T/M/D/C`) + Classic Mac offline UI contract (`SCR-00`..`SCR-13`). | `verify_harness.py` (`skill:`, `path:`) |
| **Tier 3 — Passive External Archive** | `_external_harnesses/` (ignored by `.gitignore` & `.ignore`) | Non-destructive archive of former root `skills/` (`skills-archive/`), `specialists/` (`11` research repos), `paper-qa/` (`PaperQA2`), and `.taste-skill/` (`taste-skill-legacy/`). Zero orphan `160000` gitlinks remain (`git submodule status` exits `0`). | `verify_harness.py` (`git:`, `root:`) |

## 2. Antigravity Runtime Capabilities Mapped to Follow-Up Research Tasks

- **Codebase & Minimal-Diff Engineering**: `ponytail`, `ponytail-audit`, `ponytail-review`, `managing-python-dependencies` (strictly `.venv\Scripts\python.exe`).
- **Literature Expansion & PDF Provenance (When User Authorizes)**: `literature-search-openalex`, `literature-search-arxiv`, `literature-search-europepmc`, `paper-finder`, `paper-processing`, `dataset-curator`, `curated-dataset-viewer`, `scientific-literature_citations_viewer_mcp`.
- **ML Benchmarking & Statistical Rigor (`EXP-07`)**: `ml-best-practices` (holdout discipline, bootstrap 95% CIs, paired statistical testing).
- **Intentionally Skipped Hooks/Plugins**: Zero third-party shell hooks (`hooks.json`, `*.sh`) exist inside `.agents/`; `dak-setup` (GCP Data Agent Kit) remains unused because `slr-engine` is a 100% local SQLite/Python application.
