# Glossary: Rayyan

| Term | Product meaning | Equivalent in `slr-engine` | Source |
|---|---|---|---|
| Review | Top-level systematic review container holding imported searches, articles, stages, samples, and collaborators (`id`, `is_blind`, archived state). | Project workspace (`projects` / SQLite database) | `[doc SRC-005]` |
| Workbench | Primary split-pane screening UI with 15+ left-sidebar facets, article list, abstract detail + include/exclude keyword highlights, and Include/Maybe/Exclude decision buttons. | `SCR-04` Title/Abstract Screening + `SCR-05` Full-Text Screening | `[doc SRC-001]`, `[doc SRC-009]` |
| Blind Mode | Review toggle (`is_blind`) hiding collaborators' screening decisions, labels, and exclusion reasons until switched off. | `crosscheck.py` blind CSV packet export (`blind_20pct`) | `[doc SRC-005]` |
| Customization | Polymorphic per-article annotation recorded via `/customize`: screening vote (`included`: `1`/`0`/`-1`), user labels, exclusion reasons (`__EXR__` prefix), or stage-scoped extraction answers. | `screening_decisions`, `exclusion_reasons`, `evidence_values` | `[doc SRC-005]` |
| Systematic Auto-Resolver | Paid feature (Essential+) that automatically resolves high-confidence duplicate pairs rather than forcing manual pair-by-pair resolution. | `dedup.py` automated clustering (currently manual confirm only) | `[doc SRC-001]`, `[doc SRC-005]` |
| Stage | Named review sub-phase (`phase`: screening/extraction, `type`: included/maybe) with stage-scoped customizations (`__SYSTEM__STAGE__{stage_id}`) and custom extraction questions. | `protocol_versions` / screening stages (`T&A`, `Full-Text`, `Extraction`) | `[doc SRC-005]` |
| Sample | Assigned subset of articles created for training, calibration, or split team workloads (`1` on Free, unlimited on Advanced+). | `allocation` / blind 20% cross-check packet | `[doc SRC-001]`, `[doc SRC-005]` |
| ResearchPilot | Rayyan's 5-mode GenAI suite (AI Reviewer, AI Analyzer, Chat with Your Data, Auto Extraction, Help Center Mode); Business/Enterprise gated except Help Center Mode. | `ai/screening_v1`, `ai/screening_v2`, `ai/extraction`, `ai/rag` | `[doc SRC-001]`, `[doc SRC-003]` |
| AI Relevance Ratings | Built-in ML classifier computing 1-5 star relevance predictions via `calculate_ratings` from initial user Include/Exclude votes (included on Free). | `ai/active_learning.py` TF-IDF + LogisticRegression `prioritize_v1` | `[doc SRC-001]`, `[doc SRC-005]` |
