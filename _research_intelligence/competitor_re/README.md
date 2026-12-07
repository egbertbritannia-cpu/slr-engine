# Competitive Intelligence & Clean-Room Upgrade Knowledge Base (`_research_intelligence/competitor_re/`)

Read-only competitive reverse engineering of **13 open-source / SDK / benchmark repositories** (`oss/`) and **12 Cloud/Web SaaS Systematic Literature Review (SLR) platforms** (`saas/`) evaluated against `slr-engine` (`d059531662c7e4ac0d782ba038185417c16a2ac4`, SQLite `v19`, `SCR-00`..`SCR-13`, `src/slr_engine/` unmodified).

---

## 1. Quick Reading Guide

| File / Directory | Purpose | Read When... |
|---|---|---|
| [`RECON_MAP.md`](RECON_MAP.md) | Cross-product synthesis across all 12 SaaS + 13 OSS/companion repos (lifecycle matrix, UX click efficiency, AI/RAG provenance benchmarks, data-model convergence, barriers, aggregated `378`-review pain points) | You want the big-picture landscape or architectural trade-offs |
| [`features.csv`](features.csv) | Unified deduplicated parity matrix (`52` rows: `45` scored canonical capabilities, `2` `skip`s, `5` `slr-engine`-unique differentiators), scored via `parity.py` | You want machine-readable capability parity & module citations |
| [`parity.md`](parity.md) | Weighted parity report (`43.8 / 100`, `7 / 19` must-haves complete) + per-competitor scores across all 12 SaaS KBs | You want weakest-first gaps and build order |
| [`UPGRADE_BLUEPRINT.md`](UPGRADE_BLUEPRINT.md) | Prioritized clean-room roadmap (`P0` Quick Wins, `P1` High-Value Differentiators, `P2` Strategic, `Out-of-Scope`) mapped to `src/slr_engine/`, SQLite `v20+`, worker jobs, and `SCR-00`..`SCR-13` | You are planning implementation sprints or `EXP-06`/`EXP-07` fixes |
| [`HARNESS_RUNS.md`](HARNESS_RUNS.md) | Verbatim CLI commands, timestamps, exit codes, and outputs for `re_index.py`, `reviews.py`, `parity.py`, `check-kb.mjs --closing`, and `repomix`/`CLI-Anything` notes | You are auditing verification evidence & reproducibility |
| [`slr_themes.json`](slr_themes.json) | Domain-extended `reviews.py` regex taxonomy (`18` complaint themes + `6` request themes) | You are re-running or extending public user-review analysis |
| [`oss/`](oss/CLONE_MANIFEST.md) | Source-level OSS teardowns (`asreview*`, `colrev*`, `search-query`, `bib-dedupe`, `paper-qa`, `parsifal`, `eppi-reviewer-er4`, `rayyan-python-sdk`, `elicit-*`) | You need concrete module/algorithm contrasts |
| [`saas/`](saas/) | 12 L4 observe-only SaaS knowledge bases (`covidence`, `rayyan`, `distillersr`, `eppi-reviewer`, `cadima`, `parsifal-web`, `silvi-ai`, `pico-portal`, `laser-ai`, `nested-knowledge`, `elicit`, `scispace`) | You need screen (`S-###`), flow (`FL-###`), rule (`R-###`), ERD (`E-###`), barrier (`BR-###`), or verbatim review evidence for a specific SaaS |

---

## 2. OSS & Companion Repo Index (`oss/`)

- [`oss/CLONE_MANIFEST.md`](oss/CLONE_MANIFEST.md) — Verification table for all 13 shallow (`--depth 1`), hook-disabled (`core.hooksPath=NUL`) clones under `_external_harnesses/competitors/`, reconciliation with pre-existing `_external_harnesses/paper-qa`, and `re_index.py` lookup log.
- [`oss/asreview.md`](oss/asreview.md) — `asreview` + `asreview-makita` + `asreview-datatools` + `asreview-insights` (`ActiveLearningCycle`, `elas_u5`, `WSS@95`, `ATD`, `NConsecutiveIrrelevant`).
- [`oss/colrev.md`](oss/colrev.md) — `colrev` + `search-query` + `bib-dedupe` (15-state Git/BibTeX lifecycle, 10-platform AST translator, 16-block/26-rule deduplication, PDF `QualityModel`).
- [`oss/paper-qa.md`](oss/paper-qa.md) — `future-house/paper-qa` (MMR + per-chunk RCS `0-10` distillation, `<think>` JSON repair, `pqac-*` keys, Retraction Watch).
- [`oss/parsifal.md`](oss/parsifal.md) — `vitorfs/parsifal` (MIT Django monolith: PICOC keyword-synonym builder, 7 typed extraction fields, weighted QA cutoff, `.docx` export).
- [`oss/saas-oss-companions.md`](oss/saas-oss-companions.md) — `EPPI-Centre/ER4` (**`FSL-1.1-MIT`**), `rayyan-python-sdk`, `elicit/api-examples`, and `elicit/elicit-paper-search-eval` (BioASQ `5,486` questions).

---

## 3. Cloud SaaS Dossier Index (`saas/<slug>/`)

| Slug | Product | `parity.py` Score | `reviews.py` Rows (`exit`) | `check-kb.mjs --closing` |
|---|---|---:|---:|---|
| `covidence` | [Covidence](saas/covidence/recon.md) | 51.1 | 109 (`0`) | `OK.` (`0` errors) |
| `rayyan` | [Rayyan](saas/rayyan/recon.md) | 55.8 | 85 (`0`) | `OK.` (`0` errors) |
| `distillersr` | [DistillerSR](saas/distillersr/recon.md) | 48.6 | 35 (`0`) | `OK.` (`0` errors) |
| `eppi-reviewer` | [EPPI-Reviewer](saas/eppi-reviewer/recon.md) | 48.6 | 14 (`0`) | `OK.` (`0` errors) |
| `cadima` | [CADIMA](saas/cadima/recon.md) | 75.0 | 11 (`0`) | `OK.` (`0` errors) |
| `parsifal-web` | [Parsifal (Web)](saas/parsifal-web/recon.md) | 60.4 | 37 (`0`) | `OK.` (`0` errors) |
| `silvi-ai` | [Silvi AI](saas/silvi-ai/recon.md) | 61.4 | 0 (`2`) | `OK.` (`0` errors) |
| `pico-portal` | [PICO Portal](saas/pico-portal/recon.md) | 53.2 | 18 (`0`) | `OK.` (`0` errors) |
| `laser-ai` | [Laser AI](saas/laser-ai/recon.md) | 38.5 | 3 (`0`) | `OK.` (`0` errors) |
| `nested-knowledge` | [Nested Knowledge](saas/nested-knowledge/recon.md) | 39.2 | 5 (`0`) | `OK.` (`0` errors) |
| `elicit` | [Elicit](saas/elicit/recon.md) | 42.7 | 12 (`0`) | `OK.` (`0` errors) |
| `scispace` | [SciSpace](saas/scispace/recon.md) | 45.5 | 49 (`0`) | `OK.` (`0` errors) |

---

## 4. Evidence Legend & Clean-Room Governance

- **Evidence Tags (L4 Observe-Only)**:
  - `[doc SRC-###]` — Primary public source documented in `saas/<slug>/sources.md` (help center, API spec, pricing, ToS, peer-reviewed evaluation).
  - `[obs EV-###]` — Recorded public artifact in `evidence/index.csv`.
  - `[inf] Q-###` — Explicit inference tracked in `saas/<slug>/questions.md`.
- **Clean-Room Firewall**: Zero accounts created, zero paywalls/CAPTCHAs bypassed, zero `install.sh`/`install.ps1` executed, and **zero** verbatim code, SQL DDL, schemas, or prompts copied from `FSL-1.1-MIT` (`EPPI-Centre/ER4`), copyleft, or proprietary SaaS sources into `slr-engine` or `UPGRADE_BLUEPRINT.md`.
- **Workspace Integrity**: `src/slr_engine/`, `tests/`, `docs/`, and pre-existing `_research_intelligence/*` files remain untouched.
