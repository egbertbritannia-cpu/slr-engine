# OSS Teardown: PaperQA2 (`future-house/paper-qa`) & Pre-Existing Clone Reconciliation

## 1. Metadata, Clone Verification & Reconciliation

| Location | Remote URL | HEAD SHA | License | Stack & Footprint |
|---|---|---|---|---|
| `_external_harnesses/competitors/paper-qa` | `https://github.com/future-house/paper-qa.git` | `c692d0dfeac4a0296599f7fe21a253a58b7ac12a` | `Apache-2.0` | Python (`59` `.py` across core + `paperqa-pymupdf`, `paperqa-pypdf`, `paperqa-docling`, `paperqa-nemotron`) |
| `_external_harnesses/paper-qa` (pre-existing) | `https://github.com/future-house/paper-qa` | `c692d0dfeac4a0296599f7fe21a253a58b7ac12a` | `Apache-2.0` | Identical file tree (`0` extra, `0` missing), `core.hooksPath = NUL`, clean `git status --short` |

> **URL Note**: `https://github.com/FutureHouse/paper-qa.git` returned `Repository not found` under `git ls-remote`; the active repository lives at `https://github.com/future-house/paper-qa.git` (matching existing `_external_harnesses/paper-qa` used for `EXP-07` comparisons).

---

## 2. Architecture & Data / State Model

- **Pydantic Document Collection (`src/paperqa/docs.py::Docs`)**: Holds in-memory `docs: dict[DocKey, Doc | DocDetails]`, `texts: list[Text]`, `docnames: set[str]`, and a `VectorStore` (`src/paperqa/llms.py::NumpyVectorStore` by default, or optional `QdrantVectorStore`) with `mmr_lambda` Maximal Marginal Relevance diversity search.
- **Session & Provenance Objects (`src/paperqa/types.py`)**:
  - `Context`: Associates an answerable summary (`context`), raw chunk (`text: Text`), `score: int` (`0-10`), and deterministic 8-char hash ID `pqac-{id}` (`Context.populate_id`, `REFERENCE_TEMPLATE = "pqac-{id}"`).
  - `PQASession`: Tracks `question`, `raw_answer`, `answer`, `formatted_answer`, `contexts`, `used_contexts` (computed property `{c.id for c in self.contexts if c.id in self.raw_answer}`), `has_successful_answer`, `cost`, `token_counts`, `config_md5`, and `tool_history`.
- **Pluggable PDF Readers (Workspace Packages)**:
  - `packages/paper-qa-pymupdf/src/paperqa_pymupdf/reader.py`
  - `packages/paper-qa-pypdf/src/paperqa_pypdf/reader.py`
  - `packages/paper-qa-docling/src/paperqa_docling/reader.py` (structured table + layout parsing)
  - `packages/paper-qa-nemotron/src/paperqa_nemotron/reader.py` (multimodal page parsing)
- **Metadata & Retraction Enrichment (`src/paperqa/clients/`)**: Enriches chunks with Crossref (`crossref.py`), OpenAlex (`openalex.py`), Semantic Scholar (`semantic_scholar.py`), Unpaywall (`unpaywall.py`), journal quality (`journal_quality.py`), and Crossref **Retraction Watch** CSV matching (`src/paperqa/clients/retractions.py::RetractionDataPostProcessor`, tagging `DocDetails.is_retracted`).
- **Agentic Environment (`src/paperqa/agents/env.py::PaperQAEnvironment`, `tools.py::EnvironmentState`)**: Exposes stateful tools to an LDP / Aviary agent (`paper_search`, `clinical_trials_search`, `gather_evidence`, `gen_answer`, `reset`, `complete`) or deterministic non-agent execution (`FAKE_AGENT_TYPE = "fake"` in `src/paperqa/agents/main.py::run_agent`).

---

## 3. Core Algorithms & Provenance Mechanics

### 3.1 Ranking & Contextual Summarization (RCS) (`src/paperqa/docs.py::Docs.aget_evidence`)
1. **MMR Vector Retrieval (`Docs.retrieve_texts`)**: Embeds `Text` chunks lazily (`_build_texts_index`) and fetches `2 * k` candidates via `texts_index.max_marginal_relevance_search` to balance query similarity and document diversity (`mmr_lambda`).
2. **Parallel Per-Chunk Evidence Scoring (`map_fxn_summary` in `src/paperqa/core.py`)**: Evaluates every retrieved chunk concurrently (`gather_with_concurrency`) using `summary_json_system_prompt` (`src/paperqa/prompts.py`), asking the LLM to extract relevant facts/quotes and output `{summary, relevance_score: 0-10}` (or `"Not applicable"`).
3. **Resilient JSON Repair (`src/paperqa/core.py::llm_parse_json`)**: Strips `<think>...</think>` blocks from reasoning models, repairs unescaped newlines/backslashes, normalizes `"8/10"` fractions to integers, and falls back to regex extraction before raising retryable `LLMBadContextJSONError`.
4. **Zero-Score Filtering**: Drops contexts with `score <= 0` (`docs.py#L583`), preventing irrelevant chunks from polluting the synthesis context window.

### 3.2 Synthesis & Citation-Key Grounding (`Docs.aquery`, `prompts.py`, `types.py`)
- **Strict Citation-Key Constraints (`src/paperqa/prompts.py::CITATION_KEY_CONSTRAINTS`, `qa_prompt`)**: Forces the answer generator to emit exact parenthetical keys `(pqac-d79ef6fa)` matching supplied contexts, or abstain with `CANNOT_ANSWER_PHRASE = "I cannot answer"`.
- **Post-Generation Formatting (`PQASession.populate_formatted_answers_and_bib_from_raw_answer`)**: Strips unreferenced contexts, maps `pqac-*` keys to bibliography entries, and computes `used_contexts` from `raw_answer`.
- **Important Grounding Caveat**: Unlike `slr-engine`, PaperQA2 verifies **key syntax** (`pqac-*`) and `summary` relevance scores (`0-10`), **not** exact verbatim substring containment against the original PDF page text.

---

## 4. CLI / Agent-Native & UI Patterns (`CLI-Anything` Perspective)

- **Agent-Native Tool Protocol (`src/paperqa/agents/tools.py`)**: Every capability (`PaperSearch`, `GatherEvidence`, `GenerateAnswer`, `Reset`, `Complete`) is a Pydantic `NamedTool` operating on explicit `EnvironmentState`, returning structured status lines (`Status: Paper Count=X | Relevant Papers=Y | Current Evidence=Z | Current Cost=$...`) and persisting `AnswerResponse` objects to `SearchIndex` (`agents/main.py::agent_query`).
- **Missing SLR Layer**: PaperQA2 is an **ad-hoc scientific QA / deep-research RAG engine**, NOT a PRISMA-compliant Systematic Literature Review workbench — it has no protocol freeze, no PICO/IC/EC governance, no V1/V2 screening audit trail, no dual-reviewer $\kappa$, no structured extraction forms, and no deterministic SQLite WAL project ledger (its index is file/pickle/JSON-based).

---

## 5. Direct Contrast vs `slr-engine`

| Capability | PaperQA2 (`future-house/paper-qa`) | `slr-engine` Current State | Assessment & Clean-Room Lesson |
|---|---|---|---|
| **Relevance Filtering Before Synthesis (RCS)** | `Docs.aget_evidence` + `map_fxn_summary` scores each chunk `0-10` with per-chunk summarization & JSON repair (`llm_parse_json`), dropping `score == 0` | `ai/reranking.py::rerank` scores `0-3` integers and sorts, passing full raw `passage["text"]` into `ai/rag.py::draft_answer` | **PaperQA2 stronger on noise reduction**: `slr-engine` `EXP-06` (`claim_support = 0.20` on `qwen3.5:4b`) suffers when noisy passages fill `max_context_chars=12000`; RCS-style per-passage evidence distillation + `<think>` stripping could boost `qwen3.5:4b` faithfulness while keeping `slr-engine`'s verbatim quote gate. |
| **Retrieval Diversity & Persistence** | `NumpyVectorStore.max_marginal_relevance_search` (MMR `2*k -> k`), no persistent FTS5 lexical BM25 | `ai/retrieval.py::hybrid_search_details` (BM25 + `nomic-embed-text` cosine RRF, persisted `ai_passages` + `ai_embedding_versions`) | **Complementary**: `slr-engine` has hybrid lexical+dense RRF and SQLite persistence (plus unused `ai_passage_fts` on disk), while PaperQA2 adds MMR diversity and Docling table parsing (`paper-qa-docling`). |
| **Citation & Verbatim Provenance** | Key-level `(pqac-xxxxxxxx)` citation formatting (`PQASession`), no verbatim substring check | `ai/rag.py#L128-L139` enforces `passage_id` + `evidence_id` + exact `quote in passage["text"]` AND `quote in approved_quote` | **`slr-engine` strictly stronger on provenance**: PaperQA2 permits paraphrased summaries without substring verification; `slr-engine` guarantees zero fabricated quotes. |
| **Retraction Screening** | `clients/retractions.py::RetractionDataPostProcessor` checks DOI against Crossref Retraction Watch CSV | No automated retraction check on imported `papers` (`claim_retractions` is internal only) | **PaperQA2 stronger**: Checking DOIs against local/cached Retraction Watch metadata at import/V2 is a high-value SLR safeguard. |
| **SLR Governance & Offline Determinism** | None (single-question QA sessions, cloud LLM defaults via `litellm`, no PRISMA/protocol/screening) | Full PRISMA 2020 + SWT302 workbench, SHA-256 frozen protocols/snapshots, local Ollama `127.0.0.1:11434`, 13 lease-backed worker jobs | **`slr-engine` vastly stronger for SLR**: PaperQA2 cannot run a defensible PRISMA systematic review on its own. |
