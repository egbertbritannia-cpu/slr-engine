# OSS Teardown: CoLRev Ecosystem (`colrev` + `search-query` + `bib-dedupe`)

## 1. Metadata & Clone Verification

| Repo | URL | HEAD SHA | License | Stack & Footprint |
|---|---|---|---|---|
| `colrev` | `https://github.com/CoLRev-Environment/colrev.git` | `ad740524bef4c3a777ebef91d50d93bd5125edb3` | `MIT` | Python `>=3.10,<3.14` (`477` `.py`), GitPython + BibTeX + SQLite local index + GROBID/TEI + Click CLI |
| `search-query` | `https://github.com/CoLRev-Environment/search-query.git` | `045e2136576ae8553b752d5925761387b077f715` | `MIT` | Python (`92` `.py`), multi-platform query AST parser/linter/translator |
| `bib-dedupe` | `https://github.com/CoLRev-Environment/bib-dedupe.git` | `3036ab9e10c163e15539b78bfc286fb0f4d474d5` | `MIT` | Python (`37` `.py`), `pandas` + `rapidfuzz` blocked bibliographic entity resolution |

---

## 2. Architecture & Data / State Model

### 2.1 Git-Backed Repository & 15-State Lifecycle (`colrev`)
- **Central Orchestrator (`colrev/review_manager.py::ReviewManager`)**: Manages a Git-versioned SLR repository (`data/records.bib`, `settings.json`, `data/search/`, `data/pdfs/`, `data/dedupe/`, `output/`). Every operation (`search`, `load`, `prep`, `dedupe`, `prescreen`, `pdf_get`, `pdf_prep`, `screen`, `data`) commits deterministic diffs via `colrev/ops/commit.py`, turning Git history itself into the audit log and PRISMA transition ledger (`colrev/ops/trace.py`, `colrev/ops/status.py`).
- **Monotonic Record State Machine (`colrev/constants.py::RecordState`)**: Enforces 15 ordered states:
  `md_retrieved(1)` $\rightarrow$ `md_imported(2)` $\rightarrow$ `md_needs_manual_preparation(3)` $\rightarrow$ `md_prepared(4)` $\rightarrow$ `md_processed(5)` $\rightarrow$ `rev_prescreen_excluded(6)` / `rev_prescreen_included(7)` $\rightarrow$ `pdf_needs_manual_retrieval(8)` / `pdf_imported(9)` / `pdf_not_available(10)` $\rightarrow$ `pdf_needs_manual_preparation(11)` / `pdf_prepared(12)` $\rightarrow$ `rev_excluded(13)` / `rev_included(14)` $\rightarrow$ `rev_synthesized(15)`.
- **Field-Level Provenance (`colrev/constants.py::FieldSet`)**: Tracks per-record `colrev_masterdata_provenance` (`MD_PROV`), `colrev_data_provenance` (`D_PROV`), `colrev_origin` (`ORIGIN`, list of source-file/record keys), and `colrev_status` (`STATUS`), plus a local SQLite curated metadata index (`colrev/env/local_index_sqlite.py`, `~/.colrev/sqlite_index.db`) and GROBID TEI XML parser (`colrev/env/grobid_service.py`, `colrev/env/tei_parser.py`).
- **Modular Quality Model (`colrev/record/qm/quality_model.py::QualityModel`)**: Auto-discovers pluggable metadata checkers (`colrev/record/qm/checkers/*.py` — e.g., `missing_field`, `page_range`, `mostly_all_caps`, `inconsistent_with_entrytype`) and PDF checkers (`colrev/record/qm/pdf_checkers/*.py` — `no_text_in_pdf`, `pdf_incomplete`, `title_not_in_pdf`, `author_not_in_pdf`).
- **Package Endpoint Architecture (`colrev/package_manager/package_manager.py::PackageManager`)**: Pluggable endpoints for search sources (`crossref`, `arxiv`, `acm_digital_library`, `ais_library`, etc.), prep, prescreen (`prescreen_cli`, `prescreen_table`, `conditional_prescreen`), PDF retrieval/prep, screen (`screen_cli`), and data synthesis (`conceptual_review`, `critical_review`, `bibliography_export`).

---

## 3. Core Algorithms & Provenance Mechanics

### 3.1 Cross-Database Query AST, Linting & Translation (`search-query`)
- **Typed AST (`search_query/query.py::Query`)**: Factory `Query.create(...)` constructs `AndQuery`, `OrQuery`, `NotQuery`, `NEARQuery` (proximity distance), `RangeQuery`, and `Term` nodes with `SearchField` and character-span `position`.
- **Versioned Platform Parsers, Linters & Translators (`search_query/parser.py::parse`)**: Dispatches across `wos` (Web of Science), `pubmed`, `ebscohost`, `scopus`, `embase`, `medline`, `ovid`, `google scholar`, `psycinfo`, `nlm` using registry-mapped parser versions (both inline and numbered list-style queries via `_detect_is_list`).
- **Semantic Translation Example (`search_query/pubmed/translator.py::PubmedTranslator`)**:
  - `_expand_flat_or_chains`: expands `[tiab]` into explicit `TITLE OR ABSTRACT` subtrees when moving from PubMed to platforms without a combined `[tiab]` index.
  - `_combine_tiab`: merges `AB OR TI` terms back into `[tiab]` when translating to PubMed and prints broadening warnings when `AB` lacks a paired `TI`.
  - `_collapse_near_queries`: handles proximity operators (`NEAR/k`) when targeting engines without native proximity support.
  - Platform linters (`ebscohost/linter.py`, `pubmed/linter.py`, `wos/linter.py`) catch operator precedence, implicit operator ambiguity, and invalid field tags *before* search execution.

### 3.2 High-Precision Blocked Deduplication (`bib-dedupe` + `colrev/ops/dedupe.py`)
- **4-Stage Pipeline (`bib_dedupe/bib_dedupe.py`)**: `prep()` $\rightarrow$ `block()` $\rightarrow$ `match()` $\rightarrow$ `export_maybe()` / `import_maybe()` $\rightarrow$ `cluster` (`bib_dedupe/cluster.py::get_connected_components`).
- **16 Multi-Key Blocking Rules (`bib_dedupe/block.py::block_fields_list`)**: Avoids $O(N^2)$ pairwise comparisons by hashing non-empty field combinations (`{AUTHOR_FIRST, YEAR}`, `{TITLE_SHORT, PAGES}`, `{CONTAINER_TITLE_SHORT, VOLUME, NUMBER}`, `{DOI}`, `{ABSTRACT}`, etc.) and tagging `require_title_overlap` when blocking on non-title keys.
- **Explicit Rule-Based Matching (`bib_dedupe/match_conditions.py`)**: Evaluates `26` `duplicate_conditions` and `8` `non_duplicate_conditions` as pandas query predicates combining continuous similarities (`AUTHOR`, `TITLE`, `CONTAINER_TITLE`) with `non_contradicting(VOLUME, NUMBER, PAGES, YEAR, DOI, ABSTRACT)` — explicitly handling early-view-vs-final-publication (`volume` missing + `pages` starting at `1-`), missing container titles (GROBID PDFs), and journal-vs-conference exclusions.
- **Same-Source Guard & Set-Disjoint Clustering**:
  - `bib_dedupe/cluster.py::depth_first_search` refuses to merge two records belonging to the same `search_set` (`if node_set in component_sets: return`).
  - `colrev/ops/dedupe.py::same_source_merge` enforces the equivalent cross-origin check (`same_sources` in `Fields.ORIGIN`) so two distinct papers from the same database query are not falsely collapsed.

---

## 4. CLI / Agent-Native & UI Patterns (`CLI-Anything` Perspective)

- **CLI-First & Interactive REPL (`colrev/ui_cli/cli.py`)**: Uses `click` + `click_repl` + `inquirer` so every lifecycle step (`colrev init`, `search`, `load`, `prep`, `dedupe`, `prescreen`, `pdf-get`, `pdf-prep`, `screen`, `data`, `status`, `validate`) works in both one-shot scripts and an interactive REPL, backed by `colrev/ops/advisor.py` ("next action" guidance).
- **Agent-Native Strengths**: Plain-text Git + BibTeX (`records.bib`) + JSON (`settings.json`) makes state inspectable by coding agents (`AGENTS.md` is shipped directly in `colrev`!). However, `colrev` is weaker for non-technical desktop reviewers (no GUI, relies on Docker for GROBID, heavy Git mental model, lacks `--json` standardized envelopes across all CLI subcommands, and lacks blind dual-reviewer $\kappa$ conflict adjudication UI).

---

## 5. Direct Contrast vs `slr-engine`

| Capability | CoLRev Ecosystem | `slr-engine` Current State | Assessment & Clean-Room Lesson |
|---|---|---|---|
| **Boolean Query AST & Translation** | `search-query` (`Query`, `PubmedTranslator`, `wos`/`ebscohost`/`pubmed` parsers + linters) | `src/slr_engine/workflows/search/boolean_ast.py` (`parse_boolean_query`, `to_s2` only; `AND/OR/NOT` + quotes) | **`search-query` far stronger**: `slr-engine` lacks field-scoped AST nodes, `NEAR/k`, syntax linting, and OpenAlex/PubMed/Scopus translators. |
| **Deduplication Blocking & Rules** | `bib-dedupe` (16 `block_fields_list` rules, 26 `duplicate_conditions`, 8 `non_duplicate_conditions`, set-disjoint DFS) + `same_source_merge` | `src/slr_engine/workflows/search/discovery.py` (DOI+exact title, or `year+first_word` + `rapidfuzz.ratio >= 94`) & `dedup.py` | **`bib-dedupe` stronger on recall/precision; `slr-engine` stronger on decision preservation**: `slr-engine`'s `paper_aliases` + `dedup_candidates` + refusal to merge reviewed papers (`dedup.py#L29-L36`) is safer, while adopting `bib-dedupe`-style multi-key blocking & non-duplicate guardrails would fix `discovery.py`'s fragile single-word prefix block. |
| **PDF Quality Checks** | `colrev/record/qm/pdf_checkers/` (`no_text_in_pdf`, `pdf_incomplete`, `title_not_in_pdf`, `author_not_in_pdf`) + GROBID TEI | `src/slr_engine/workflows/extraction/documents.py` (PyMuPDF text extraction + OCR fallback check) | **CoLRev stronger on automated sanity checks**: `title_not_in_pdf` / `author_not_in_pdf` catches mis-attached PDFs before V2 screening/RAG. |
| **Active Learning & Grounded RAG** | No built-in active learning, vector/BM25 RAG, or quote-verified extraction | `ai/active_learning.py`, `ai/retrieval.py`, `ai/rag.py`, `workflows/extraction/evidence.py::save_evidence` | **`slr-engine` stronger**: CoLRev delegates screening/synthesis to manual BibTeX/CLI or external scripts without verbatim provenance or local LLM synthesis. |
| **SWT302 / PRISMA & Dual Review** | Git commit trace (`ops/trace.py`), no blind 20% $\kappa$ cross-check or PICO/GAP rubric | `workflows/screening/crosscheck.py`, `workflows/review/team_import.py`, `workflows/reporting/quality.py` | **`slr-engine` stronger**: Purpose-built for PRISMA 2020 + blind dual-review $\kappa$ + SWT302 `P1`–`P5` + deterministic `.zip` snapshot locks. |
| **Persistence & Multi-User UX** | Git + BibTeX files (`records.bib`); zero GUI | SQLite WAL (`v19`, 79 tables) + Classic Mac Streamlit UI (`SCR-00`..`SCR-13`) + 13 worker jobs | **Complementary**: `slr-engine`'s relational SQLite WAL avoids BibTeX merge conflicts and gives a real GUI, while `colrev` shows the value of a clean CLI (`colrev status` / advisor). |
