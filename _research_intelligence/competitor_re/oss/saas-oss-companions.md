# OSS & SDK Companion Teardowns (`ER4`, `rayyan-python-sdk`, `elicit-*`)

## 1. Metadata & Clean-Room License Firewall

| Repo | URL | HEAD SHA | License | Stack & Footprint |
|---|---|---|---|---|
| `eppi-reviewer-er4` | `https://github.com/EPPI-Centre/ER4.git` | `35b7c1e9dfef683a91c53fd516548b41242e5c7c` | **`FSL-1.1-MIT`** *(source-available; non-competing restriction)* | C# / .NET (`770` `.cs`), MS SQL (`464` `.sql`), Angular (`174` `.ts`, `1,597` `.js`, `125` `.html`) |
| `rayyan-python-sdk` | `https://github.com/rayyansys/rayyan-python-sdk.git` | `dbae70bba6c2df3f030c05bcb6a4c1bda37b77d2` | `MIT` | Python (`34` `.py`, HTTP client SDK over Rayyan REST API) |
| `elicit-api-examples` | `https://github.com/elicit/api-examples.git` | `89e24c1b28510079aad24fcd73f8052858cc7257` | `MIT` | Python (`7` `.py`), JS (`7` `.js`), shell/CLI/MCP/Slack integrations |
| `elicit-paper-search-eval` | `https://github.com/elicit/elicit-paper-search-eval.git` | `010b6abc530d9e37d9e1fc3bd115f841395dc494` | `MIT` | Python (`8` `.py`), frozen BioASQ `5,486`-question benchmark |

> **FSL-1.1-MIT Clean-Room Firewall**: For `EPPI-Centre/ER4`, this teardown records high-level architectural capabilities, controller surfaces, and clean-room contrasts only. Zero verbatim C#, TypeScript, SQL DDL, stored procedures, or prompt text is reproduced here or permitted in any `slr-engine` implementation.

---

## 2. EPPI-Reviewer (`EPPI-Centre/ER4`) — Architectural Teardown

### 2.1 System Architecture (`README.md`, `ERCentralAPI/`, `EPPIReviewer4.2015/`)
- **Multi-Client Monolith Sharing Server Business Objects**: Legacy Silverlight/CSLA client (`EPPIReviewer4.2015/EppiReviewer4`) and modern Angular ER6 client (`ERCentralAPI/ER-Web-Client`) both call a shared C# business layer (`EPPIReviewer4.2015/Server/BusinessClasses`) fronted by ASP.NET controllers (`ERCentralAPI/ER-Web/Controllers/`) and a public read/visualiser portal (`ERCentralAPI/WebDatabasesMVC`).
- **Dual-Database MS SQL Architecture (`README.md`, `ERCentralAPI/SQL Changes Manager/`)**: Separates review corpus data (`Reviewer` DB) from account/subscription/logging state (`ReviewerAdmin` DB), migrating schema via ordered scripts in `SQL Changes Manager` rather than ORM migrations (because coding-link graphs and hierarchical codesets rely heavily on relational SQL logic).
- **Closed ML Add-On Boundary**: As explicitly documented in `README.md`, ER4/ER6 excludes its production ML active-learning/classifier code and EPPI Mapper (`eppimapper`) from the public repository; only the orchestration controllers (`ClassifierController.cs`, `PriorirtyScreeningController.cs`, `MagClassifierContactController.cs`) appear in `ERCentralAPI/ER-Web/Controllers/`.

### 2.2 Core Functional Surfaces Observed in `ERCentralAPI/ER-Web/Controllers/`
- **Hierarchical Codesets & Flexible Coding (`CodesetController.cs`, `ItemSetListController.cs`)**: Supports arbitrary tree-structured coding schemes (screening inclusion/exclusion, RoB, data extraction) attached to items and PDF spans (`EPPIReviewer4.2015/EppiReviewer4/PDFCoding/`).
- **Multi-Arm & Timepoint Outcomes (`ArmTimepointLinkListController.cs`, `OutcomeListController.cs`, `MetaAnalysisController.cs`)**: Models structured study arms, follow-up timepoints, quantitative outcomes, and direct statistical meta-analysis (effect sizes, heterogeneity) — a major capability gap in lightweight SLR tools.
- **Cross-Tabulation, Frequencies & Comparison Reconciliation (`CrossTabController.cs`, `FrequenciesController.cs`, `ComparisonsController.cs`, `WorkAllocationContactListController.cs`)**: Built-in work-allocation queues, multi-coder comparisons/reconciliation, and frequency/cross-tab matrices.
- **OpenAlex / MAG Living Search & Citation Matching (`MagMatchAllController.cs`, `MagSearchListController.cs`, `MAGRelatedPaperRunListController.cs`, `MAGSimulationListController.cs`)**: Integrates Microsoft Academic Graph / OpenAlex-era paper matching, continuous related-paper runs, and classifier simulation.
- **Zotero & PDF Export Utilities (`ZoteroController.cs`, `ExportPDFs/`)**: Bi-directional Zotero sync and bulk PDF export utility.

---

## 3. Rayyan Python SDK (`rayyansys/rayyan-python-sdk`) — Architectural Teardown

### 3.1 Client Facade & API Resource Model (`rayyan/reviews/__init__.py`)
- **`Review` Facade Class**: Composes 13 resource mixins over HTTP (`ReviewBase`, `ReviewSamples`, `ReviewCriteria`, `ReviewQuestions`, `ReviewExports`, `ReviewImporters`, `ReviewAiScreeners`, `ReviewArticles`, `ReviewCustomizations`, `ReviewMetadata`, `ReviewFulltext`, `ReviewEmbeddings`, `Duplicates`).
- **Notable API Mechanics**:
  - **Custom `SEARCH` HTTP Verb (`rayyan/reviews/articles.py::ReviewArticles.results`)**: Uses HTTP `SEARCH` with form-encoded body parameters (`extra[article_ids][]`, `extra[fulltext_types][]="pr"`, facet filters) to avoid URL length limits on complex corpus queries.
  - **Scoped Stage & Question Keying (`rayyan/reviews/customizations.py`)**: Represents multi-stage screening labels, exclusion reasons (`EXCLUSION_REASON_PREFIX = "__EXR__"`), and data-extraction answers uniformly as scoped `customize` plans (`stage_scope`, `stage_question_answer_key`) rather than separate REST resources.
  - **Programmable AI Screener & Embeddings (`rayyan/reviews/ai_screeners.py::ReviewAiScreeners`, `embeddings.py`)**: Triggers async server-side LLM screeners (`POST /reviews/{id}/ai_screeners` with `ai_model_name`, e.g., `"gpt-4.1-mini"`) and vector embeddings; criteria CRUD lives in `ReviewCriteria` (`criteria.py`).
  - **Duplicates & Multi-Format Export (`rayyan/duplicates.py::Duplicates`, `rayyan/reviews/exports.py::ReviewExports`)**: Exposes duplicate resolution actions (`duplicate_action`, `isDeletedArticle`) and filtered exports in `csv`, `ris`, `bib`, and `enw`.

---

## 4. Elicit API Examples & BioASQ Benchmark (`elicit/api-examples`, `elicit/elicit-paper-search-eval`)

### 4.1 End-to-End Systematic Review API & Agent Surfaces (`elicit-api-examples`)
- **Single-Call Async SLR Pipeline (`python/5_systematic_review.py`)**: `POST https://elicit.com/api/v2/sessions/systematic-reviews` accepts `{researchQuestion, searches: [{query, corpus, maxResults}], abstractScreening: {criteria: [{name, instructions}]}, extraction: {questions: [{name, instructions}]}, generateReport: true}` and polls `GET .../systematic-reviews/{sessionId}` (`status` + `executionStage`) to yield 7-day presigned CSV exports per stage (`search`, `screen`, `fulltext`, `extract`) plus a synthesized `report` (`summary`, `pdf`).
- **Agent-Native CLI & Hosted MCP Server (`integrations/cli/elicit.py`, `integrations/mcp/README.md`)**:
  - `elicit.py` is a zero-dependency Python stdlib CLI (`search`, `trials`, `report`, `sessions`, `resume`) cleanly surfacing API errors and polling workflows.
  - `https://elicit.com/api/mcp` exposes 8 OAuth-protected MCP tools (`search_papers`, `search_trials`, `create_report`, `get_report`, `create_systematic_review`, `get_systematic_review`, `list_sessions`, `resume_session`), making Elicit natively callable by coding/research agents.

### 4.2 Deterministic Retrieval Evaluation Harness (`elicit-paper-search-eval/score.py`)
- **Reproducible BioASQ Gold Benchmark (`5,486` questions, `56,168` gold PMIDs, `data/manifest.json` SHA-256 hashes)**:
  - **Tiered Identifier Matching (`score.py::first_matches`)**: Matches retrieved candidates against gold standards in strict priority (`pmid` -> normalized `doi` -> normalized punctuation-stripped `title`), preventing double credit and catching publisher-URL DOIs (`onlinelibrary.wiley.com/doi/10.1111/...` bug fix documented in `README.md` that recovered +1.3 to +1.5 recall points).
  - **Publication-Year Cutoff Integrity**: Enforces pre-cutoff filtering at query time or deterministic post-filtering + renumbering so future papers cannot inflate recall.

---

## 5. Direct Contrast vs `slr-engine` (`src/slr_engine/`)

| Capability | Companion Ecosystem (`ER4` / `Rayyan SDK` / `Elicit`) | `slr-engine` Current State | Clean-Room Takeaway |
|---|---|---|---|
| **Agent-Native CLI & MCP Surface** | `elicit.py` (stdlib CLI) + `elicit` MCP (`8` tools); `rayyan-python-sdk` full programmatic API | Streamlit UI (`ui/app.py`) + worker entrypoint (`core/worker.py`) only — no domain CLI or local MCP server | **Gap**: Adding a read/write `--json` CLI (per `CLI-Anything`) or local-only MCP wrapper over `workflows/` + `ai/` would unlock agent workflows without touching UI. |
| **Multi-Arm / Timepoint & Meta-Analysis** | `ER4` (`ArmTimepointLinkListController`, `OutcomeListController`, `MetaAnalysisController`) | `SCR-07` flat 10-column `evidence_values` + qualitative `claims` (`synthesis.py`); no quantitative meta-analysis or nested arm/timepoint schema | **Gap**: Nested arm/outcome extraction & summary statistics are key upgrades for clinical/quantitative SLRs. |
| **Hierarchical Codesets & PDF Region Coding** | `ER4` (`CodesetController`, `EPPIReviewer4/PDFCoding`) | Page-level `document_pages` + normalized substring quotes (`evidence.py`) | **`slr-engine` stronger on verbatim quote proof**; adding PDF bounding-box/highlight coordinates on `evidence_values` would match `PDFCoding` UX. |
| **Programmatic Retrieval Eval Rigor** | `elicit-paper-search-eval/score.py` (SHA-256 `manifest.json`, 3-tier `pmid`/`doi`/`title` matching, `@10..@200` macro/micro recall) | `ai/evaluation/retrieval_evaluation.py` & `evaluation_sets.py` (`EXP-07` unmeasured on real PDFs) | **Direct alignment**: `slr-engine`'s pre-locked `ai_evaluation_sets` already has SHA-256 locking; adopting tiered DOI/URL extraction & `@k` reporting strengthens `EXP-07`. |
| **Local-First Governance & Human Gate** | `ER4` (SQL Server SaaS), `Rayyan` (cloud Ruby SaaS), `Elicit` (cloud API + LLM screening/extraction) | Local SQLite WAL + offline Ollama (`127.0.0.1:11434`) + `ai_*` proposal isolation + SHA-256 protocol/snapshot locks | **`slr-engine` strictly stronger** on offline sovereignty, zero cloud lock-in, and anti-HARKing human-gated provenance. |
