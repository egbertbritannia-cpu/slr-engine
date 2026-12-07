# OSS Teardown: ASReview Ecosystem (`asreview` + `makita` + `datatools` + `insights`)

## 1. Metadata & Clone Verification

| Repo | URL | HEAD SHA | License | Stack & Footprint |
|---|---|---|---|---|
| `asreview` | `https://github.com/asreview/asreview.git` | `79d568212b2b0a78f9fd7be3c5117dfb890489f9` | `Apache-2.0` | Python `>=3.10` (`122` `.py`), Flask + SQLAlchemy + SQLite, React SPA (`154` `.js`, `5` `.html`) |
| `asreview-makita` | `https://github.com/asreview/asreview-makita.git` | `272efe11b59d397aadaaf004315755ce550149cd` | `MIT` | Python (`40` `.py`, Jinja simulation workflow generator) |
| `asreview-datatools` | `https://github.com/asreview/asreview-datatools.git` | `32c5e3b5e65042716bd70bad17f0ff4da84f908b` | `MIT` | Python (`16` `.py`, `rispy`, `ftfy`, `pyalex`) |
| `asreview-insights` | `https://github.com/asreview/asreview-insights.git` | `c48b781c9f640fa6e730632ac0bdf06e133c98cb` | `Apache-2.0` | Python (`13` `.py`, `numpy`, `matplotlib`) |

---

## 2. Architecture & Data / State Model

### 2.1 Project Container & SQLite Schema (`asreview`)
- **Project Layout (`asreview/project/api.py::Project`)**: Each `.asreview` project is a zippable directory (`VERSION = 3`) containing:
  - `project.json` + `project.json.lock` (`filelock.FileLock`, validated by `asreview/project/schema.py::SCHEMA`).
  - `data/` (immutable raw input files preserved verbatim for export merging).
  - `feature_matrices/` (cached sparse `.npz` / dense matrices keyed by feature extractor).
  - `results.db` (SQLite database managed by `asreview/database/database.py::Database`, `CURRENT_DATABASE_VERSION = 3`, paired with SQLAlchemy `DataStore` in `asreview/database/store.py`).
- **Core Tables (`asreview/database/database.py::Database.create_tables`)**:
  - `record` (in `DataStore`): bibliographic rows with `record_id` and **`group_id`** (dedup equivalence class — labeling or querying one record atomically propagates across its `group_id` via `WITH target_group AS (...)` CTEs in `Database.label_record` and `Database.query_top_ranked`).
  - `results`: `(record_id UNIQUE, label, classifier, querier, balancer, feature_extractor, training_set, time, note, tags JSON, user_id)` — stores both priors (`querier IS NULL`) and active-learning-selected labels, plus pending records (`label IS NULL`).
  - `last_ranking`: `(record_id UNIQUE, ranking, classifier, querier, balancer, feature_extractor, training_set, time)` — replaced atomically inside `BEGIN IMMEDIATE` (`Database._write_last_ranking`) with self-healing `CREATE TABLE IF NOT EXISTS`.
  - `decision_changes`: audit log populated automatically by SQLite triggers `trg_results_delete` and `trg_results_label_update` (`WHEN OLD.label IS NOT NEW.label`).
- **Background Execution (`asreview/webapp/_task_manager/task_manager.py::TaskManager`)**: Multi-process `RunModelProcess(mp.Process)` pool (`DEFAULT_TASK_MANAGER_WORKERS = 2`) backed by `ProjectQueueModel` and a localhost TCP socket (`127.0.0.1:5101`) notifying completion/failure — rather than polling a lease table.
- **Extension Plugin Registry (`asreview/extensions.py`, `pyproject.toml`)**: Uses `importlib.metadata` entry points across `asreview.entry_points`, `asreview.models.classifiers`, `asreview.models.queriers`, `asreview.models.balancers`, `asreview.models.feature_extractors`, `asreview.models.stoppers` (allowing external plugins like `asreview-dory` for `multilingual-e5-large`).

---

## 3. Core Algorithms & Provenance Mechanics

### 3.1 Modular Active Learning Pipeline (`asreview/learner.py`, `asreview/models/`)
- **`ActiveLearningCycle` (`asreview/learner.py`)**: Decouples five pluggable stages serialized as `ActiveLearningCycleData` (`to_meta()` / `from_meta()` / `to_file()`):
  1. **Feature Extractor (`asreview/models/feature_extractors.py`)**: `Tfidf` (Pipeline of `TextMerger(["title", "abstract"])` + `TfidfVectorizer` with `ngram_range=(1,2)`, `sublinear_tf=True`) and `OneHot`.
  2. **Classifier (`asreview/models/classifiers.py`)**: `SVM` (`LinearSVC`), `Logistic` (`LogisticRegression`), `NaiveBayes` (`MultinomialNB`), `RandomForest`.
  3. **Balancer (`asreview/models/balancers.py`)**: `Balanced` (`compute_sample_weight` targeting configurable `ratio` of class `0` to class `1` normalized to `len(y)`).
  4. **Querier (`asreview/models/queriers.py`)**: `Max` (top-ranked relevant), `Uncertainty` (closest to `0.5` or `0`), `Random`, `TopDown`, `HybridMaxRandom`, `HybridMaxUncertainty` (`_mix_indices` at `mix_probability=0.95` to prevent local-minimum trap / SAFE exploration).
  5. **Stopper (`asreview/models/stoppers.py`)**: `NLabeled`, `QuantileLabeled`, `NConsecutiveIrrelevant`, `IsFittable`, `LastRelevant` (simulation oracle).
- **Pre-Tuned ELAS Presets (`asreview/models/models.py::AI_MODEL_CONFIGURATIONS`)**: Ships SYNERGY+-optimized defaults (`elas_u5` = `LinearSVC(loss="squared_hinge", C=0.0240)` + `Balanced(ratio=9.242)` + `Tfidf(ngram_range=(1,2), sublinear_tf=True)`; `elas_l3` = `SVM` + `multilingual-e5-large`).

### 3.2 Simulation & Evaluation Ecosystem (`simulate.py`, `makita`, `insights`)
- **`Simulate` (`asreview/simulation/simulate.py`)**: Replays screening on labeled datasets with multi-cycle support (e.g., Cycle 1 `Random` until `IsFittable` -> Cycle 2 `elas_u5` until `NConsecutiveIrrelevant`), `group_id` label propagation (`_propagate_record_info`), and built-in `loss` + `ndcg`.
- **`asreview-makita` (`asreviewcontrib/makita/entrypoint.py::MakitaEntryPoint`)**: Generates reproducible batch simulation scripts (`basic`, `arfi`, `modelmatrix`, `prior`) across multiple datasets, seeds (`--prior-seed`, `--model-seed`), and AI configs (`--ai`), plus automated metric/plot aggregation scripts.
- **`asreview-insights` (`asreviewcontrib/insights/metrics.py`, `algorithms.py`)**: Computes standard SLR active-learning metrics: `recall(intercept)`, **`wss(intercept)`** (Work Saved over Sampling, e.g., `WSS@95`), **`erf(intercept)`** (Extra Relevant records Found), **`loss`** (normalized AUC loss), **`atd`** (Average Time to Discovery), and `tp`/`fp`/`tn`/`fn`/`tnr` at recall thresholds.

### 3.3 Data Tools (`asreview-datatools`, `asreview/data/ris.py`)
- **`RISReader` / `RISWriter` (`asreview/data/ris.py`)**: Strips Zotero XHTML `<p>` tags and preserves ASReview labels in RIS `notes` (`ASReview_relevant`, `ASReview_irrelevant`).
- **`deduplicate_data` (`asreviewcontrib/datatools/dedup.py`)**: Supports exact PID (`doi` normalized) or fuzzy similarity (`ftfy.fix_text` + regex normalization + optional NLTK stopword removal + `difflib.SequenceMatcher` length-bucketed `<5` chars, threshold `0.98`). *Limitation*: drops duplicates destructively from the DataFrame rather than retaining an auditable alias graph.
- **`snowball` (`asreviewcontrib/datatools/snowball.py`)**: Uses `pyalex.Works()` in batches of `100` (`OPENALEX_MAX_OR_LENGTH`) for `forward_snowballing` (`cites=id`) and `backward_snowballing` (`referenced_works`).

---

## 4. CLI / Agent-Native & UI Patterns (`CLI-Anything` Perspective)

- **Plugin CLI (`asreview/__main__.py::main`)**: Dispatches subcommands dynamically via `importlib.metadata` entry points (`asreview lab`, `asreview simulate`, `asreview data ...`, `asreview plot ...`, `asreview makita ...`, `asreview metrics ...`).
- **Agent-Readiness**: Strong separation of simulation/metrics (`asreview-insights` emits structured JSON via `get_metrics()` + `print_metrics()`), declarative cycle configs (`ActiveLearningCycle.to_file()`), and non-interactive batch generation (`makita`). However, interactive `lab` screening relies on a Flask + React SPA (`asreview/webapp/app.py`) rather than an interactive REPL or headless CLI screening command.
- **Lifecycle Scope**: ASReview is intentionally **Title/Abstract V1 screening + active learning only** — zero protocol locking, zero PDF full-text screening (V2), zero data extraction, zero RoB/quality rubric, zero synthesis/RAG, and zero PRISMA flow accounting.

---

## 5. Direct Contrast vs `slr-engine`

| Capability | ASReview Ecosystem | `slr-engine` Current State | Assessment & Clean-Room Lesson |
|---|---|---|---|
| **Active Learning Model** | `ActiveLearningCycle` (`elas_u5`: `LinearSVC` + `Balanced(9.242)` + `Tfidf(1,2)` + `HybridMaxRandom`) | `src/slr_engine/ai/active_learning.py::prioritize_v1` (`TfidfVectorizer()` default 1-gram + `LogisticRegression(class_weight="balanced")`) | **ASReview stronger**: `slr-engine` lacks bigrams/sublinear TF, `SVM`/classifier choice, `Hybrid` exploration mixing, and stopping rules (`NConsecutiveIrrelevant`). |
| **AL Evaluation Metrics** | `asreviewcontrib/insights/metrics.py` (`WSS@95`, `ERF@10`, `ATD`, normalized `loss`, `recall` curves) + `makita` | `src/slr_engine/ai/evaluation/ai_evaluation.py` (recall@budget placeholder; `EXP-07` unmeasured) | **ASReview stronger**: `slr-engine` should adopt clean-room `WSS@95`, `ATD`, and `loss` in `ai_evaluation.py` for offline active-learning replay. |
| **Decision Persistence & Audit** | `results.db` (`results`, `last_ranking`, `decision_changes` triggers) | `src/slr_engine/core/schema.py` (`screening_decisions`, `ai_queue_orders`, `protocol_versions`, `snapshots`) | **`slr-engine` stronger**: Immutable append-only `screening_decisions`, `SHA-256` protocol locks, and verbatim quote requirement (`workflows/screening/screening.py::decide`). |
| **Dedup Propagation** | `group_id` equivalence in `Database.label_record`; destructive `datatools/dedup.py` | `paper_aliases` + `dedup_candidates` (`workflows/search/dedup.py::resolve_candidate`) | **`slr-engine` stronger on auditability**: non-destructive alias mapping + human candidate adjudication; ASReview's `ftfy` normalization is a clean improvement. |
| **Full SLR Lifecycle** | V1 screening + OpenAlex snowballing (`datatools/snowball.py`) only | End-to-end `SCR-00`..`SCR-13`: Protocol, Multi-source, V1, PDF V2, Snowballing, Extraction, Blind 20% Cross-check, GraphRAG, PRISMA `.zip` | **`slr-engine` vastly broader**: ASReview has no V2 PDF, no extraction, no cross-check $\kappa$, no synthesis, and no PRISMA export. |
| **Agent-Native CLI** | Modular subcommands (`simulate`, `data`, `metrics`, `makita`) with JSON output | Streamlit UI (`ui/app.py`) + worker CLI (`core/worker.py`) only; no domain CLI | **ASReview stronger**: `slr-engine` lacks a `CLI-Anything`-style deterministic CLI (`--json`) for agent/scripted operation. |
