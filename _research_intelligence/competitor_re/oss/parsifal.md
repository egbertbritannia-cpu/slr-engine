# OSS Teardown: Parsifal (`vitorfs/parsifal`)

## 1. Metadata & Clone Verification

- **Repo URL**: `https://github.com/vitorfs/parsifal.git`
- **HEAD SHA**: `9015a42a48d160f8eb911d3c95288bbefac327f9`
- **License**: `MIT` (`LICENSE`, Copyright 2018 Vitor Freitas — *note*: permissible MIT, not GPL)
- **Stack & Footprint**: Python / Django web monolith (`241` `.py`, `83` `.html` Bootstrap/jQuery templates, `29` `.js`), `bibtexparser`, `xlwt`, `python-docx`, `ElsevierClient`.

---

## 2. Architecture & Data / State Model

- **3-Phase Django App Structure (`parsifal/apps/reviews/`)**:
  - `planning/` (`views.py`, `forms.py`, `urls.py`): PICOC fields directly on `Review` (`population`, `intervention`, `comparison`, `outcome`, `context`), `Question`, `Keyword` (self-referential `synonym_of` + `related_to` `P/I/C/O`), `SelectionCriteria` (`I` / `E`), `QualityQuestion` + `QualityAnswer` + `quality_assessment_cutoff_score`, `DataExtractionField` + `DataExtractionLookup`.
  - `conducting/` (`views.py`, `models.py`): `SearchSession` (generic base search string + per-`Source` adapted search strings + optional `ElsevierClient` Scopus/ScienceDirect JSON search), `Article` (`UNCLASSIFIED='U'`, `REJECTED='R'`, `ACCEPTED='A'`, `DUPLICATED='D'`, single `selection_criteria` FK, `finished_data_extraction` flag), `QualityAssessment`, `DataExtraction`.
  - `reporting/` (`views.py`, `export.py`): `export_review_to_docx` (`python-docx`) and `xlwt` spreadsheet exports.
  - `library/` (`models.py::Document`): basic shared document/citation storage (`StudySelection`, `Study`).
- **Concurrency & Persistence**: Standard Django ORM (PostgreSQL/SQLite in dev) with shared-write `co_authors` M2M (`Review.is_author_or_coauthor`) — **zero** independent blind screening tables, **zero** conflict/adjudication records, **zero** background worker queue (synchronous Ajax views + `ElsevierClient` HTTP calls).

---

## 3. Core Algorithms & Provenance Mechanics

- **Search String Construction & Reuse (`conducting/views.py`)**:
  - `planning` lets reviewers build `Keyword` rows tagged with `P/I/C/O` and nested `synonym_of` synonyms, then generate/edit a base `SearchSession(source=None)` and clone/adapt it per `Source` via `import_base_string`.
  - `elsevier_search` wraps `parsifal/utils/elsevier/client.py::ElsevierClient` for live Scopus / ScienceDirect queries.
- **Deduplication (`models.py::Review.get_duplicate_articles`)**:
  - Groups non-`DUPLICATED` articles purely by exact `django.utils.text.slugify(article.title)`! No DOI normalization, no fuzzy similarity, no year/author blocking, and no alias table — simply flags duplicates with `Article.status = 'D'`.
- **Screening & Quality Gate (`models.py`, `conducting/views.py`)**:
  - **Single-stage screening**: `Article.status` (`U/R/A/D`) conflates title/abstract and full-text screening (no V1 vs V2 separation, no PDF viewer/text extraction, no verbatim quote verification).
  - **Weighted Quality Cutoff (`Review.get_final_selection_articles`)**: Annotates accepted articles with `Sum("qualityassessment__answer__weight")` and filters `score__gt=self.quality_assessment_cutoff_score`.
- **Typed Data Extraction (`models.py::DataExtractionField`, `DataExtraction`)**:
  - Supports 7 explicit field types: `BOOLEAN_FIELD ('B')`, `STRING_FIELD ('S')`, `FLOAT_FIELD ('F')`, `INTEGER_FIELD ('I')`, `DATE_FIELD ('D')`, `SELECT_ONE_FIELD ('O')`, `SELECT_MANY_FIELD ('M')` backed by `DataExtractionLookup`, with per-type setter validation (`_set_boolean_value`, `_set_float_value`, `_set_integer_value`).
- **Word `.docx` Export (`reporting/export.py::export_review_to_docx`)**:
  - Renders structured Protocol + Conducting sections (PICOC bullets, Research Questions, Keyword/Synonym table, Search Strings, IC/EC, Quality Checklist, Imported Study counts) directly into `.docx`.

---

## 4. CLI / Agent-Native & UI Patterns (`CLI-Anything` Perspective)

- **Traditional Server-Rendered MVC**: Logic is tightly coupled to Django HTTP `request.POST` Ajax endpoints (`save_objective`, `save_question`, `build_quality_assessment_table` returning raw HTML strings!).
- **Agent-Readiness**: **Low** — no domain CLI (only Django `manage.py`), no `--json` API endpoints, no deterministic export bundle manifest, and no headless screening/extraction API.

---

## 5. Direct Contrast vs `slr-engine`

| Capability | Parsifal (`vitorfs/parsifal`) | `slr-engine` Current State | Assessment & Clean-Room Lesson |
|---|---|---|---|
| **PICOC Keyword & Synonym Builder** | `Keyword` (`P/I/C/O` + `synonym_of`) + per-`Source` `SearchSession` cloning | `SCR-02` `ui/protocol_inputs.py` + `workflows/protocol.py` (free-text PICO + `search_string` + `source_queries`) | **Parsifal stronger on query-building UX**: Structured `P/I/C/O` keyword+synonym table makes reproducible search-string synthesis easier for students/SWT302 teams. |
| **Typed Data Extraction Forms** | `DataExtractionField` supports `7` typed fields (`Boolean/String/Float/Integer/Date/SelectOne/SelectMany`) | `SCR-07` `workflows/extraction/evidence.py:45-55` & `extraction.py` (`10`-column SWT302 or custom schema with `number`/`url`-validated `evidence_fields` + `Tin cậy` rubric) | **Parsifal stronger on field typing**: `slr-engine` validates `number`/`url` custom fields, whereas Parsifal adds `Boolean`/`Date`/`SelectOne`/`SelectMany` lookup enums. |
| **Weighted Quality Cutoff** | `QualityQuestion` + `QualityAnswer` weights + `quality_assessment_cutoff_score` | `workflows/synthesis/rubric.py` (`4`-item `Tin cậy` rubric per study, advisory/readiness) | **Complementary**: `parsifal`'s customizable weighted checklist pairs well with `slr-engine`'s 4-item rubric. |
| **Deduplication & Provenance** | `slugify(article.title)` only; no DOI, no fuzzy match, no raw source hash | `workflows/search/discovery.py` + `dedup.py` (DOI + normalized title/author + RapidFuzz $\ge 94$ + `paper_aliases` + SHA-256 `raw_sha256`) | **`slr-engine` vastly stronger**: Parsifal misses title punctuation/subtitle variants and destroys provenance. |
| **Screening, PDFs & Dual-Review** | Single `Article.status`, no PDF parser, no blind dual screening, no $\kappa$ | V1 + PDF V2 + verbatim quote verification + blind 20% cross-check $\kappa$ + conflict adjudication + local AI/RAG | **`slr-engine` vastly stronger**: Parsifal lacks V1/V2 split, PDF grounding, blind cross-check, PRISMA 2020 counts, and anti-HARKing locks. |
| **Manuscript / DOCX Export** | `export_review_to_docx` produces ready-to-edit Word protocol/methods draft | `workflows/reporting/exporting.py` exports `.zip` (`JSON` + `manifest.json` + CSV/Markdown) | **Parsifal stronger on academic `.docx` deliverable**: Adding clean-room `.docx` / structured Methods export from `snapshots` would directly serve thesis/SWT302 users. |
