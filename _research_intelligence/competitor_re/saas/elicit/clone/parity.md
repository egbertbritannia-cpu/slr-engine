# Parity Assessment — Elicit vs `slr-engine`

Verified against `src/slr_engine/` modules (`core/`, `workflows/`, `ai/`, `ui/`) and quantified in `features.csv` via `parity.py`:

## Where `slr-engine` Trails Elicit
- **Stage-Separated Full-Text Quote Exclusions (`F-008`)**: `slr-engine` runs V1/V2 screening (`automation.py`, `SCR-04`, `SCR-05`), whereas Elicit isolates `screening_fulltext` with independent criteria and binds a verbatim quote to every failed criterion `[doc SRC-005]`.
- **Retraction Filtering (`F-004`)**: Elicit exposes `PaperFilters.retracted` natively (`exclude|include|only`); `slr-engine` lacks a dedicated retraction filter flag in `source_adapters.py` `[doc SRC-003]`.
- **Institutional PDF Retrieval (`F-016`)**: Elicit's Browser Extension + EZProxy adds `+30pp` full-text yield locally; `slr-engine` (`documents.py`) relies on Unpaywall OA + manual PDF import `[doc SRC-024]`.
- **Multi-Tab Gather (`F-003`) & Multimodal Figure/Table Extraction (`F-010`)**: `slr-engine` supports OpenAlex + Semantic Scholar + Boolean AST + RIS/BibTeX import, but lacks ClinicalTrials.gov tab, Zotero direct OAuth sync, and multimodal chart/figure parsing `[doc SRC-002]` `[doc SRC-006]`.
- **Programmatic Automation (`F-015`, `F-023`)**: Elicit offers a 48-path OpenAPI v2 API, hosted MCP server, and scheduled cloud `Routines` `[doc SRC-003]`.

## Where `slr-engine` Already Exceeds Elicit
- **PRISMA Sensitivity & Reproducibility**: Elicit averages only `33.3%–39.5%` search sensitivity and explicitly varies answers across runs (`SRC-023`), whereas `slr-engine` combines deterministic Boolean queries, backward/forward snowballing (`snowball.py`), `SHA-256` `protocol_versions` & `snapshots` locking, and frozen `ai_evaluation_sets` `[doc SRC-023]` `[doc SRC-028]` `[doc SRC-029]`.
- **Strict Human-Gated AI Separation & Blind Cross-Check**: `slr-engine` never auto-commits AI proposals into `screening_decisions`/`evidence_values`/`claims`, computes formal 20% blind Cohen's kappa (`crosscheck.py`, `SCR-08`), and runs zero-cost offline Ollama (`core/ollama.py`) with zero PDF cloud custody `[doc SRC-002]` `[doc SRC-032]`.
