# Topic: AI Grounding, Citation Tracing & Retrieval Accuracy (`elicit`)

Elicit was designed by Ought around **process supervision and decomposed DAG workflows** rather than monolithic single-prompt RAG `[doc SRC-008]` `[doc SRC-033]`. Its provenance and empirical track record expose clear strengths and severe methodological boundaries:

## 1. Grounding & Provenance Architecture
- **Verbatim Quote Attachment in Full-Text Screening (`S-005`)**: When a paper fails any criterion during full-text screening, Elicit attaches the exact full-text quote justifying exclusion (`R-010`) `[doc SRC-005]`.
- **Sentence-Level Extraction Provenance (`S-006` / `C-004`)**: Every extracted cell links back to direct paper quotes (`R-014`) `[doc SRC-008]`. In `10.64898/2026.10.02.26364621`, researchers rated Elicit's extraction citations helpful in `85%` of fields even when exact target matches differed `[doc SRC-030]`.
- **Library-First Source Separation (`S-008`)**: Research Agent separates `Library` hits from external 138M-corpus hits in `PublicAgentSessionSource` and prose attribution (`R-018`) `[doc SRC-003]` `[doc SRC-015]`.
- **Retraction Filtering (`R-003`)**: Unlike chat tools lacking bibliographic status hygiene, Elicit exposes `PaperFilters.retracted` (`exclude_retracted | include_retracted | only_retracted`) directly in Search API v2 `[doc SRC-003]`.

## 2. Empirical Retrieval & Synthesis Limits
- **High Precision, Low PRISMA Sensitivity**: Across `PMC12483133` (4 case studies), Elicit Pro averaged `41.8%` precision vs `7.55%` traditional searches, but only `39.5%` sensitivity (`25.5%–69.2%`) vs `94.5%` traditional `[doc SRC-028]`. Two additional replications measured `33.3%` sensitivity (`osf.io/cyu3m_v1`) and `158 / 5,285` overlap (`10.64898/2026.10.02.26364621`) `[doc SRC-029]` `[doc SRC-030]`.
- **Corpus & Cap Constraints**: Even Elicit's internal BioASQ benchmark peaks at `Recall@200 = 0.708` (`@10=0.390`) `[doc SRC-027]`, while the index holds ~138M deduplicated records with a weekly refresh lag (`R-005`) and strict API `maxResults` caps (`300`/`500`/`10,000`) (`R-001`) `[doc SRC-003]` `[doc SRC-021]`.
- **Weak Risk-of-Bias & Overconfident Conclusions**: `osf.io/cyu3m_v1` found `69.1%` annotation accuracy, near-chance Risk-of-Bias agreement ($\kappa = 0.04$), zero native quantitative meta-analysis, and a tendency toward more confident narrative conclusions than human authors `[doc SRC-029]`.
- **Structural Non-Determinism (`R-006`)**: Elicit explicitly discloses that repeating the identical query produces varying results due to LLM temperature, intentional query randomization, and silent rolling updates (`SRC-023`) `[doc SRC-023]`.

## 3. Direct Lessons for `slr-engine`
- **Adopt**: Verbatim sentence-level substring grounding (`evidence.py` already enforces normalized substring checks!), separate display of local-corpus vs external hits, and `exclude_retracted` corpus filtering.
- **Avoid / Guard Against**: Relying on semantic top-$k$ retrieval as sole SLR search (preserve deterministic Boolean + snowballing + external RIS import) and exposing non-reproducible unpinned model runs without `protocol_versions` / `snapshots` SHA-256 locking.

## Not tested
Live model-routing internals (`Q-004`) and internal prompt templates used in `screening_fulltext` vs `extracting_data` were not observed under L4 rules.
