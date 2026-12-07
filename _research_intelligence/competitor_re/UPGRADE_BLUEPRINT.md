# Clean-Room Upgrade Blueprint (`slr-engine` `v20+`)

- **Baseline**: `d059531662c7e4ac0d782ba038185417c16a2ac4` (`PRAGMA user_version = 19`, `79` tables, `13` worker jobs, `SCR-00`..`SCR-13`)
- **Current Ecosystem Parity**: **`43.8 / 100`** (`7 / 19` must-haves complete; weakest areas: `Extraction & Coding 23.1`, `Protocol & Governance 25.0`, `Full-Text & PDF 33.3`, `Screening & Active Learning 38.9`)
- **Clean-Room License Firewall**: All specifications below are original Python/SQLite designs derived strictly from L4 public documentation and behavioral analysis. **Zero** verbatim code, SQL DDL, stored procedures, or prompt text is copied from `EPPI-Centre/ER4` (`FSL-1.1-MIT`), copyleft repositories, or any proprietary SaaS platform.

---

## Non-Negotiable Invariant Guardrails (Apply to Every Item)

1. **Human-Gated AI Separation**: All AI outputs write strictly to `ai_*` / `*_proposals` tables; never auto-write `screening_decisions`, `evidence_values`, `rubric_assessments`, or `claims`.
2. **Verbatim Substring Provenance**: Every non-`N/A` evidence cell and AI screening/RAG citation must continue passing normalized/exact substring checks against the source `title + abstract`, `document["pages"][page-1]`, or `ai_passages.text` (`automation.py`, `v2.py`, `evidence.py`, `rag.py`).
3. **Cryptographic Locking & Backward Compatibility**: Every `schema.py` migration (`v20+`) MUST use `CREATE TABLE IF NOT EXISTS` and additive `_ensure_column(..., DEFAULT ...)` so `tests/fixtures/slr/compatibility/ai17-workspace.zip` (`tests/integration/core/test_repository_compatibility.py`) opens cleanly without data loss. Canonical `SHA-256` locks on `protocol_versions`, `snapshots`, and `ai_evaluation_sets` remain deterministic.
4. **Offline Classic Mac UI**: Zero CDN/external network assets in `src/slr_engine/ui/` (`tests/e2e/test_mac_shell.py`); strict HTML/Markdown escaping on all highlighted snippets.
5. **Layer Boundary**: `src/slr_engine/core/` never imports `workflows/`, `ai/`, or `ui/` except lazy dispatch in `src/slr_engine/core/worker.py`.

---

## P0 — Quick Wins & Critical Fixes (High ROI, Immediate Impact)

### P0-1. Per-Passage RCS Evidence Distillation & `<think>`-Resilient JSON Repair (`EXP-06` Fix)
- **Competitor Evidence**: `oss/paper-qa.md` (`Docs.aget_evidence` + `map_fxn_summary` `0-10` per-chunk relevance distillation + `llm_parse_json` `<think>` stripping & retry); `slr-engine` `EXP-06` (`claim_support = 0.20` on `qwen3.5:4b` when raw `12,000`-char chunks overwhelm synthesis).
- **User Pain Points Solved**: *AI hallucination & low trust* (`reviews.py` `10` complaints, `6.6` score; `ai_provenance_requests` `4` requests); *ungrounded/overconfident narrative synthesis* (`Elicit` `osf.io/cyu3m_v1`, `SciSpace` `PMC13134821`).
- **`slr-engine` Targets**:
  - `src/slr_engine/ai/reranking.py` & `src/slr_engine/ai/rag.py`: Insert an intermediate **distillation step** (`score 0-3` + `extracted_fact` + **exact verbatim `quote`** verified `quote in passage["text"]`) before `draft_answer()` packs the `12,000`-char prompt; drop `score == 0` noise passages; keep full `passage["text"]` available for substring verification (`rag.py#L132`).
  - `src/slr_engine/core/ollama.py`: Add a small stdlib `<think>...</think>` stripper & JSON recovery helper for structured Ollama outputs without relaxing schema rejection into `ai_invalid_outputs`.
  - Schema (`v20`): Add `distilled_fact TEXT` and `distilled_quote TEXT` (nullable) to `ai_rerank_runs` or a new `ai_passage_distillations(id, project_id, question, passage_id, model_digest, prompt_hash, score, fact, quote, created_at)`.
  - Worker / UI: Reuse existing `rag_answer` job (`core/worker.py`); display distilled evidence snippets alongside verified verbatim quotes in `SCR-10` (`ui/app.py`, `ui/panels.py`).
- **Invariant Check**: Preserves `rag.py#L128-L139` dual-containment (`quote in passage["text"] and quote in approved_quote`); re-run `EXP-06` 3-PDF benchmark to measure `claim_support` lift above `0.20`.

### P0-2. Automated Retraction Status Screening at Import & V2 (`Retraction Watch` / OpenAlex)
- **Competitor Evidence**: `oss/paper-qa.md` (`clients/retractions.py::RetractionDataPostProcessor`), `saas/elicit/fixes.md` (`exclude_retracted` filter), `saas/scispace/recon.md` (`PMC13134821` 0/15 retracted-citation failure).
- **User Pain Points Solved**: *Retracted-literature contamination & unreliable AI outputs* (`SciSpace` `PMC13134821`, *missing/unsolved* corpus hygiene).
- **`slr-engine` Targets**:
  - `src/slr_engine/workflows/search/discovery.py` & `source_adapters.py`: Capture OpenAlex `is_retracted` metadata flag during search/import and check normalized DOIs against an optional local cached Retraction Watch CSV/SQLite lookup (`core/paths.py`).
  - Schema (`v20`): Add `retraction_status TEXT NOT NULL DEFAULT 'unknown'` (`unknown|clear|retracted`) and `retraction_source TEXT` to `papers` via `_ensure_column`.
  - UI (`SCR-03`, `SCR-04`, `SCR-05`, `SCR-10`, `SCR-13`): Render high-visibility `[RETRACTED]` badge; warn in `quality.py::readiness()` if any `V2 INCLUDE` paper has `retraction_status='retracted'` without an explicit reviewer override note.
- **Invariant Check**: Zero silent deletion (`AGENTS.md` §4); retracted records remain visible in `01_all_records.csv` and `PRISMA` audit logs with explicit status.

### P0-3. Rapid Screening UX: PICO/IC/EC Keyword Highlighting & Keyboard Hotkeys (`SCR-04` / `SCR-05`)
- **Competitor Evidence**: `saas/covidence/fixes.md` (Tampermonkey hotkey script), `saas/rayyan/fixes.md` (programmable hotkeys + Include/Exclude highlights), `saas/pico-portal/recon.md` (`Y`/`M`/`X` + `Auto Advance` + PICO highlights), `saas/silvi-ai/recon.md` (`Bulk View` multi-abstract), `saas/distillersr/recon.md` (`smart_pico_highlighting`).
- **User Pain Points Solved**: *Screening speed, tedious manual triage & hidden criteria* (`screening_ux`: `36` reviews across `6` products, score `19.2`, #5 hate theme).
- **`slr-engine` Targets**:
  - `src/slr_engine/ui/mac/components.py`, `src/slr_engine/ui/app.py` (`_render_screening_or_evidence_stage`), and `src/slr_engine/ui/panels.py` (`screening_form`, `automation_panel`, `document_form`, `v2_panel`):
    - Render deterministic server-side HTML-escaped `<mark>` highlights for protocol P/I/C/O terms and IC/EC keywords in `SCR-04` (always visible next to title/abstract, solving PICO Portal `Minion 2021` hidden-criteria friction).
    - Add local inline JS keyboard shortcut bindings (`I` = Include, `E` = Exclude, `U` = Unsure, `J`/`K` = Next/Prev) plus an `Auto-Advance` toggle and a `Bulk View` (10-card batch review) — all 100% inline offline with zero CDN scripts.
  - Worker / Schema: Zero schema changes needed; persists via existing `workflows/screening/screening.py::decide`.
- **Invariant Check**: Strict `html.escape()` before `<mark>` insertion (`tests/e2e/test_mac_shell.py`); hotkeys only trigger explicit `screening_decisions` writes with reviewer name + reason.

### P0-4. Active Learning `ELAS` Upgrade (`ngram=(1,2)`, `LinearSVC`, `Hybrid` Mixing) + `WSS@95` / `EXP-07` Metrics
- **Competitor Evidence**: `oss/asreview.md` (`ActiveLearningCycle` `elas_u5`: `Tfidf(ngram_range=(1,2), sublinear_tf=True)` + `LinearSVC` + `Balanced` + `HybridMaxRandom(0.95)`; `asreview-insights`: `WSS@95`, `ATD`, `ERF`, `loss`; `NConsecutiveIrrelevant` stopping rule); `oss/saas-oss-companions.md` (`elicit-paper-search-eval/score.py` tiered `pmid->doi->title` matching + publisher-URL DOI extraction).
- **User Pain Points Solved**: *Black-box active learning ordering & unmeasured stopping criteria* (`ai_trust_hallucination`, `PMC13821834` PICO Portal/Rayyan; resolves `slr-engine` `EXP-07` unmeasured gap).
- **`slr-engine` Targets**:
  - `src/slr_engine/ai/active_learning.py`: Upgrade `prioritize_v1` to `TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)` with configurable `LinearSVC`/`LogisticRegression` selector and optional `HybridMaxRandom(0.95)` exploration interleaving; compute `consecutive_excludes_since_last_include` stopping telemetry.
  - `src/slr_engine/ai/evaluation/ai_evaluation.py` & `retrieval_evaluation.py`: Implement `WSS@95`, `ATD`, normalized `loss`, `Recall@k`, `MRR`, and publisher-URL DOI normalization (`onlinelibrary.wiley.com/doi/...` -> `10.1111/...`) inside `_replay_active_learning()` and retrieval evaluation.
  - UI (`SCR-04`, `SCR-13`): Display live active-learning recall curve & consecutive-irrelevant streak counter (read-only guidance, never auto-excluding).
- **Invariant Check**: Preserves `holdout_paper_ids` exclusion (`active_learning.py#L42`) and `ai_evaluation_sets` SHA-256 lock (`evaluation_sets.py`).

### P0-5. Graphical PRISMA 2020 SVG/PNG Flowchart & Filtered RIS/BibTeX Export (`SCR-13`)
- **Competitor Evidence**: `saas/covidence/fixes.md`, `saas/rayyan/fixes.md`, `saas/parsifal-web/fixes.md` (`#97`, `#98`), `saas/nested-knowledge/recon.md`, `saas/laser-ai/recon.md`.
- **User Pain Points Solved**: *PRISMA 2020 accounting & export friction* (`prisma_audit`: `52` reviews, score `27.6`, #2 hate theme; `integrations`: `112` requests).
- **`slr-engine` Targets**:
  - `src/slr_engine/workflows/reporting/exporting.py`: Generate a deterministic, offline **PRISMA 2020 SVG** (and optional local Pillow/Cairo-free SVG->PNG or pure SVG) directly from `state["prisma"]` (`main` + `snowball` + `team` branches) inside `export_snapshot()`, plus `03_final_included.ris` and `03_final_included.bib` (`rispy` / `bibtexparser` already installed in `.venv`!).
  - `src/slr_engine/ui/app.py` (`_render_export_stage`, `SCR-13`): Render the PRISMA SVG inline and offer 1-click download alongside `manifest.json` `.zip`.
- **Invariant Check**: Counts derive strictly from `quality.py::compute_prisma()` over immutable `snapshots`; SHA-256 recorded in `manifest.json`.

---

## P1 — High-Value Differentiators (Closing Weakest Parity Areas)

### P1-1. Inline Split-Pane PDF Viewer with Coordinate Jump-to-Quote & Bounding-Box Anchors (`SCR-05`, `SCR-07`)
- **Parity Area Addressed**: `Full-Text & PDF` (`33.3 / 100`), `Extraction & Coding` (`23.1 / 100`).
- **Competitor Evidence**: `saas/silvi-ai/recon.md` (`Jump to paragraph`), `saas/laser-ai/topics/ai-and-provenance.md` (flashing PDF highlight), `saas/covidence/recon.md` (`C-002` split-pane PDF), `saas/scispace/fixes.md` (math/table region snipping).
- **User Pain Points Solved**: *PDF full-text friction* (`pdf_fulltext`: `34` reviews across `9` products) & *slow manual extraction* (`extraction_rigidity`: `48` reviews across `9` products).
- **`slr-engine` Targets**:
  - `src/slr_engine/workflows/extraction/documents.py`: Add `render_page_with_highlight(db, document_id, page, quote)` using PyMuPDF `page.search_for(quote)` + `page.get_pixmap(dpi=150)` returning PNG + normalized bbox coordinates (`[x0, y0, x1, y1]`) locally with zero browser PDF.js CDN dependency. Add `CoLRev`-style PDF sanity checks (`title_not_in_pdf`, `author_not_in_pdf` warning flags).
  - Schema (`v20`): Add `bbox_json TEXT` (nullable) to `evidence_values` and `evidence_proposals`.
  - UI (`SCR-05`, `SCR-07` in `ui/app.py` & `ui/panels.py`): Side-by-side 2-column Streamlit layout — left pane renders the highlighted PDF page image with page `Prev/Next` and optional region cropper for table/equation OCR/VLM (`tesseract`/local Ollama vision); right pane shows V2 decision or extraction cell with **"Jump to PDF Quote"** button.
- **Invariant Check**: Zero external network/CDN requests (`AGENTS.md` §4); `evidence.py` substring verification continues against `document["pages"][page - 1]`.

### P1-2. Typed Extraction Fields, Controlled Vocabularies & Offline `.xlsx` Round-Trip (`SCR-07`, `SCR-09`)
- **Parity Area Addressed**: `Extraction & Coding` (`23.1 / 100`).
- **Competitor Evidence**: `oss/parsifal.md` (`7` field types: `Boolean`, `String`, `Float`, `Integer`, `Date`, `SelectOne`, `SelectMany`), `saas/cadima/recon.md` (`C-005` `.xlsx` offline round-trip), `saas/laser-ai/recon.md` (`E-010` controlled vocabularies + acceptance-rate telemetry).
- **User Pain Points Solved**: *Extraction rigidity* (`48` reviews across `9` products) & *offline team coding* (`CADIMA` `s13750-018-0115-5`).
- **`slr-engine` Targets**:
  - `src/slr_engine/workflows/protocol.py` & `extraction/evidence.py`: Extend `evidence_fields` validation beyond `text`/`number`/`url` to `boolean`, `integer`, `date` (ISO-8601), `select_one`, `select_many` with `options: [...]` controlled vocabularies.
  - `src/slr_engine/workflows/reporting/exporting.py` & `review/team_import.py`: Add validated `.xlsx` template export (`paper_id`, `title`, typed columns, `page`, `quote`, `reviewer`) and strict `.xlsx` re-importer that rejects stale `document_id` or missing verbatim `quote` substrings before staging into `contribution_evidence`.
  - `src/slr_engine/workflows/extraction/extraction.py`: Add per-field AI suggestion acceptance-rate telemetry query (`approved / total` proposals) surfaced in `SCR-07`.
- **Invariant Check**: Imported `.xlsx` cells undergo identical `evidence.py` verbatim substring checks and `SCR-09` human approval before entering `evidence_values`.

### P1-3. Agent-Native Deterministic CLI (`slr`) & Local-Only MCP Server (`CLI-Anything` Pattern)
- **Parity Area Addressed**: `Platform & Automation` (`60.0 / 100`).
- **Competitor Evidence**: `D:\reseach\specialists\harnesses\CLI-Anything\cli-anything-plugin\HARNESS.md`, `oss/colrev.md` (`colrev` Click CLI + REPL + `advisor.py`), `oss/saas-oss-companions.md` (`elicit.py` stdlib CLI + MCP tools), `saas/distillersr/recon.md` (Smart Chat MCP).
- **User Pain Points Solved**: *Tool-switching frankenstack* (`112` integration requests) & *agent/batch automation without UI clicking*.
- **`slr-engine` Targets**:
  - New module `src/slr_engine/cli.py` (thin adapter importing `core/store.py`, `workflows/*`, `ai/*`, zero business logic duplication):
    - Command groups: `project`, `protocol`, `search`, `dedup`, `screen`, `documents`, `evidence`, `crosscheck`, `synthesis`, `eval`, `jobs`, `export`, `status` (advisor "next action"), plus interactive `repl` mode (`CLI-Anything` `ReplSkin` pattern).
    - Global `--json` machine-readable output envelope (`{"ok": bool, "data": ..., "warnings": [...]}`) and `--data-dir` defaulting to `SLR_ENGINE_DATA`.
  - Optional local-stdio-only MCP wrapper (`src/slr_engine/mcp_server.py`) exposing read-only queries (`status`, `prisma`, `readiness`, `hybrid_search`) and proposal-staging jobs (`queue_v1`, `queue_rag`) over `stdio` (never binding a public network socket).
- **Invariant Check**: Every CLI/MCP mutation delegates to `workflows/*`, honoring `require_frozen()`, `ai_*` separation, and `evidence.py` quote gates.

### P1-4. Multi-Key Blocked Deduplication, Word-Level Diff UI & Cross-Source Audit (`SCR-03`)
- **Parity Area Addressed**: `Import & Deduplication` (`46.7 / 100`).
- **Competitor Evidence**: `oss/colrev.md` (`bib-dedupe` 16 `block_fields_list`, 26 `duplicate_conditions`, 8 `non_duplicate_conditions`, same-source guard), `saas/laser-ai/recon.md` (SuperDeduper 4 confidence tiers + lowest-pair clustering), `saas/rayyan/fixes.md` (Auto-Resolver).
- **User Pain Points Solved**: *Deduplication errors & manual pair fatigue* (`dedup_import`: `45` reviews, score `23.4`, `PICO Portal` 136 missed dups / 61 min).
- **`slr-engine` Targets**:
  - `src/slr_engine/workflows/search/discovery.py` & `dedup.py`: Replace single `year + first_word` prefix block (`paper_search_index`) with multi-key blocking (`doi`, `author_first+year`, `title_short+pages`, `venue_short+volume+year`), `ftfy` Unicode repair (`asreview-datatools`), non-contradicting `volume/pages/year` guardrails, and 4 confidence tiers (`very_high >= 0.95`, `high >= 0.85`, `medium >= 0.70`, `low`).
  - Schema (`v20`): Add `confidence_score REAL` and `confidence_tier TEXT` to `dedup_candidates`.
  - UI (`SCR-03`): Render word-level diff highlights between `paper_a` and `paper_b` and add a **"Confirm All Very-High-Confidence Candidates"** button (writing explicit `dedup_links` + `paper_aliases` with reviewer attribution, still refusing to merge papers with existing decisions/documents per `dedup.py#L29-L36`).

### P1-5. Multi-Platform Boolean Query Linter/Translator & PubMed/EuropePMC/CT.gov Adapters (`SCR-02`, `SCR-03`)
- **Parity Area Addressed**: `Search & Query` (`55.6 / 100`), `Protocol & Governance` (`25.0 / 100`).
- **Competitor Evidence**: `oss/colrev.md` (`search-query` typed AST, `PubmedTranslator`, platform linters, `NEAR/k`), `oss/parsifal.md` (`Keyword` `P/I/C/O` + `synonym_of` builder), `saas/nested-knowledge/recon.md` (PubMed/EuropePMC/CT.gov/OpenAlex), `saas/elicit/recon.md` (ClinicalTrials.gov 545k).
- **User Pain Points Solved**: *Integration & search reproducibility friction* (`integrations`: `112` requests, #1 user request theme).
- **`slr-engine` Targets**:
  - `src/slr_engine/workflows/search/boolean_ast.py`: Extend AST with `FieldTerm(field, value)` and `NearNode(left, right, distance)`, pre-execution syntax/precedence linter, and deterministic translators (`to_openalex`, `to_s2`, `to_pubmed`, `to_scopus`, `to_wos`).
  - `src/slr_engine/workflows/search/source_adapters.py` & `core/endpoints.py` & `core/worker.py`: Add HTTPS allowlisted adapters and resumable worker job kinds (`pubmed_page`, `europepmc_page`, `clinicaltrials_page`) + EndNote `.enw` / PubMed `.nbib` file parsers in `discovery.py`.
  - `src/slr_engine/ui/protocol_inputs.py` (`SCR-02`): Add optional Parsifal-style `P/I/C/O/C` keyword-synonym table generating the canonical Boolean string before `SHA-256` protocol freeze.

### P1-6. Standard Risk-of-Bias Checklists (`RoB 2`, `ROBINS-I`, `NOS`, `JBI`) & Stoplight Summary (`SCR-07`, `SCR-13`)
- **Parity Area Addressed**: `Quality & Risk of Bias` (`50.0 / 100`).
- **Competitor Evidence**: `saas/covidence/recon.md`, `saas/rayyan/recon.md`, `saas/silvi-ai/recon.md`, `saas/nested-knowledge/recon.md` (9 built-in checklists + Stoplight table; **warning**: Elicit $\kappa=0.04$ and NK SCA $\kappa=0.18$ prove RoB must stay human-gated!), `oss/parsifal.md` (weighted QA cutoff).
- **User Pain Points Solved**: *RoB/quality assessment friction* (`rob_quality`: `15` reviews across `6` products).
- **`slr-engine` Targets**:
  - `src/slr_engine/workflows/synthesis/rubric.py`: Refactor `QUESTIONS` into a pluggable rubric registry supporting `SWT302_4ITEM` (default when `profile == "SWT302 W7"`), `ROB2`, `ROBINS_I`, `NOS`, `JBI`, and weighted `CUSTOM_CUTOFF`, each requiring verbatim PDF quote/evidence justification per domain judgment.
  - Schema (`v20`): Add `framework TEXT NOT NULL DEFAULT 'SWT302_4ITEM'` and `domain_judgments TEXT` to `rubric_assessments` (nullable/defaulted for `ai17-workspace.zip` compatibility).
  - UI (`SCR-07`, `SCR-13`): Render offline SVG/HTML traffic-light (Stoplight) summary table and export `rob-stoplight.svg` in `exporting.py`.

---

## P2 — Strategic Capabilities (Larger Schema & Statistical Extensions)

### P2-1. Article-to-Study `1:N` Studification & Hierarchical Arm/Timepoint/Outcome Schema (`v21`)
- **Parity Area Addressed**: `Extraction & Coding` (`23.1 / 100` — #1 weakest area).
- **Competitor Evidence**: `saas/covidence/recon.md` (`E-004` Study), `saas/cadima/recon.md` (`E-006` Study), `oss/saas-oss-companions.md` (`ER4` `ArmTimepointLink` / `Outcome`), `saas/distillersr/recon.md` (`LevelFormSettings.parent_form_id`, `is_repeatable`), `saas/laser-ai/recon.md` (`Tabs -> Sections -> Subsections`).
- **`slr-engine` Targets**:
  - Schema (`v21`): Introduce `studies(id, project_id, protocol_id, label, created_at)` and `study_papers(study_id, paper_id, role, created_at)` plus `study_id`, `parent_row_id`, `arm_label`, `timepoint_label`, `repeat_index` nullable columns on `evidence_values` (defaulting `study_id` lazily to 1:1 `paper_id` for existing single-paper studies so `SWT302 W7` & `ai17-workspace.zip` stay 100% compatible).
  - `src/slr_engine/workflows/extraction/extraction.py` & `evidence.py` + `SCR-07`: Allow merging companion publications (e.g., protocol + primary trial + 2-year follow-up) under one canonical `Study` and entering repeating Arm × Timepoint × Outcome rows.

### P2-2. Built-in Quantitative Statistical Meta-Analysis & Forest Plots (`SCR-10`, `SCR-13`)
- **Parity Area Addressed**: `Synthesis & Meta-Analysis` (`42.9 / 100`).
- **Competitor Evidence**: `oss/saas-oss-companions.md` (`ER4` `MetaAnalysisController`), `saas/eppi-reviewer/fixes.md` (*"one login for everything including the stats"*), `saas/nested-knowledge/recon.md` (Fixed/Random effects, $I^2$, Forest plot).
- **`slr-engine` Targets**:
  - New deterministic module `src/slr_engine/workflows/synthesis/meta_analysis.py` using pure Python/`scipy`/`numpy` (no R runtime dependency required on Windows): inverse-variance Fixed & DerSimonian-Laird Random Effects pooling (`OR`, `RR`, `MD`, `SMD`), Cochran's $Q$, $I^2$, and deterministic SVG Forest/Funnel plot export into `SCR-10` and `SCR-13` `.zip` (`meta-analysis.json`, `forest-plot.svg`).
  - Gate strictly on `current_evidence()` verified `numeric_result_verified = 1` cells and `snapshots`.

### P2-3. Living Review Snapshot Pinning, Screened-Primary Protection & Per-ISSN AI Rights
- **Parity Area Addressed**: `Search & Query` (`55.6`), `Protocol & Governance` (`25.0`).
- **Competitor Evidence**: `saas/nested-knowledge/fixes.md` (`Nest Versions` snapshot pinning + `Usage Rights` ISSN gate), `saas/laser-ai/features.csv` (lock screened primaries on incremental batch import).
- **`slr-engine` Targets**:
  - `src/slr_engine/workflows/reporting/snapshot.py` & `SCR-10`: Allow pinning an older `snapshot_id` for `SCR-10` synthesis while `SCR-03`/`SCR-04` ingest new living-search batches; auto-skip re-queuing papers that already have verified `V1`/`V2` decisions unless `protocol_id` changed.
  - Optional `source_usage_policies` table allowing researchers to tag restricted publisher ISSNs as `ai_allowed = 0` (forcing manual-only extraction/screening for those records).

### P2-4. Local PDF Table Structure Extraction & `SCR-06` Citation Reference Mining (`Bibliomine`)
- **Parity Area Addressed**: `Full-Text & PDF` (`33.3`), `Snowballing & Citations` (`50.0`).
- **Competitor Evidence**: `oss/paper-qa.md` (`paper-qa-docling`), `oss/colrev.md` (`grobid_service.py`), `saas/nested-knowledge/recon.md` (`Bibliomine`), `saas/laser-ai/recon.md` (AI table recognition + batch validation).
- **`slr-engine` Targets**:
  - `src/slr_engine/workflows/extraction/documents.py`: Use PyMuPDF `page.find_tables()` (built into `pymupdf 1.28.2`, zero new dependencies!) to serialize structured Markdown/JSON tables per page for `evidence_page` and `v2_page` prompts, plus local bibliography regex/Crossref DOI resolution on PDF reference sections feeding `SCR-06` manual snowballing candidates.

---

## Explicitly Out-of-Scope / Skip (Preserving `slr-engine` Identity)

| Competitor Capability | Source Precedent | Why Explicitly Excluded from `slr-engine` |
|---|---|---|
| **Multi-Tenant Cloud Auth, SSO/SAML, RBAC & Stripe/Credit Billing** | All 12 Cloud SaaS (`BR-###`) | `slr-engine` is a `$0`, offline, single-operator Windows desktop workbench; cloud accounts introduce outages (`Parsifal` HTTP 500s), expiry lockouts (`EPPI-Reviewer`), and credit-burn traps (`SciSpace`, `Elicit`). |
| **Autonomous AI Auto-Apply / Unreviewed Threshold Writes** | `Nested Knowledge` (`AST Apply`, `Thresholding`), `DistillerSR` (`DAISY`) | Violates `AGENTS.md` §4 **Human-Gated AI Separation** and destroys PRISMA audit defensibility. |
| **Horizontal Non-SLR Writing Suite (AI Writer, Word Track Changes, Slides/Posters, Paraphraser, AI Detector)** | `SciSpace` (`BR-004`) | Outside systematic review methodology; paraphrasing/humanizer tools conflict with scientific integrity. |
| **Elastic Multi-Hundred-Million Hosted Semantic Index** | `Elicit` (`138M`), `SciSpace` (`280M+`) | Redundant vs OpenAlex/Semantic Scholar/PubMed/EuropePMC APIs and risks Elicit's `33–39%` SLR search sensitivity drop. |
| **Commercial Proprietary Document-Delivery / Citation Gatekeepers** | `Article Galaxy` (`Laser`), `RightFind` (`DistillerSR`), `LibKey` (`PICO Portal`), `Embase`/`Scite` (`NK`) | Requires enterprise institutional contracts; mitigated via Unpaywall OA + clean local PDF folder / EZProxy user-supplied ingest. |
| **Mobile iOS/Android Apps & Public Web Hosting** | `Rayyan` mobile, `CADIMA` public registry, `EPPI Visualiser` | Desktop Windows Python/Streamlit scope (`AGENTS.md`); public sharing handled via deterministic `.zip` + `manifest.json`. |
