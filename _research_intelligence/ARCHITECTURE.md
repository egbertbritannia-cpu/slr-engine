# System, Data, and AI Architecture (`[VERIFIED]`)

## 1. Runtime Process & Storage Topology

```mermaid
flowchart LR
    subgraph Desktop["Windows Host (scripts/start.ps1)"]
        UI["Streamlit Process
src/slr_engine/ui/app.py
SCR-00..SCR-13"]
        WK["Worker Process
slr_engine.core.worker
13 Job Kinds / 300s Lease"]
    end
    subgraph DataDir["SLR_ENGINE_DATA (%USERPROFILE%\SLR-Engine)"]
        SQL[("slr.sqlite3
WAL | user_version=19
79 Relational + 1 FTS5 Tables")]
        BLOBS["raw_sources/ | documents/*.pdf
highlights/*.png | exports/*.zip"]
    end
    subgraph Services["Loopback & Opt-In HTTPS (core/endpoints.py)"]
        OLL["Ollama 127.0.0.1:11434
qwen3.5:4b + nomic-embed-text"]
        WEB["OpenAlex | Semantic Scholar
Unpaywall | arXiv / Zenodo"]
    end
    UI --> SQL
    WK --> SQL
    UI --> BLOBS
    WK --> BLOBS
    WK --> OLL
    WK --> WEB
```

## 2. Database Architecture (`core/schema.py`, `v19`)

- **`79` Relational Tables** across 7 domains:
  1. *Governance (`6`)*: `projects`, `protocol_versions`, `stage_reviews`, `review_notes`, `snapshots`, `backups`.
  2. *Discovery & Dedup (`11`)*: `source_runs`, `source_run_authorizations`, `source_batches`, `source_records`, `source_errors`, `papers`, `paper_aliases`, `dedup_links`, `dedup_candidates`, `citation_runs`, `citation_edges`.
  3. *Screening & Cross-Check (`12`)*: `screening_decisions`, `screening_inputs`, `ai_screening_runs`, `ai_screening_items`, `ai_pilot_references`, `crosscheck_packets`, `crosscheck_items`, `independent_reviews`, `evidence_crosschecks`, `conflicts`, `team_imports`, `ai_pdf_attempts`.
  4. *Documents & Extraction (`9`)*: `documents`, `document_pages`, `manual_page_texts`, `evidence_values`, `study_rubrics`, `ai_v2_runs`, `ai_v2_findings`, `ai_extraction_runs`, `ai_extraction_proposals`.
  5. *Synthesis & Critic (`8`)*: `claims`, `claim_evidence`, `claim_retractions`, `research_gaps`, `ai_synthesis_runs`, `ai_synthesis_batches`, `ai_critic_runs`, `ai_critic_findings`.
  6. *Retrieval, GraphRAG & Active Learning (`19`)*: `ai_passages`, `ai_embedding_versions`, `ai_index_runs`, `ai_retrieval_runs`, `ai_rerank_runs`, `ai_graph_runs`, `ai_graph_edges`, `ai_graph_reviews`, `ai_rag_runs`, `ai_rag_claims`, `ai_claim_traces`, `ai_claim_assessments`, `ai_active_models`, `ai_active_rankings`, `ai_protocol_suggestions`, `ai_agent_runs`, `ai_invalid_outputs`, etc.
  7. *Worker & Evaluation (`14`)*: `jobs`, `resource_leases`, `ai_evaluation_sets`, `ai_evaluation_batches`, `ai_evaluation_reports`, etc.
- **FTS5 Virtual Tables**: `ai_passage_fts` on disk (created/updated in `retrieval.py#L104-L114`, **never queried**) + transient `:memory:` `passages` FTS5 rebuilt per search (`retrieval.py#L261`).

## 3. Architectural Drift (Documented vs Implemented vs Deprecated)

- **Implemented**: Deterministic Python workflows + 13 SQLite worker job types + 14 Classic Mac System 7 screens (`docs/screen-spec.md`).
- **Documented Vision Only (`docs/architecture/SLR_Multi_Agent_Architecture.md`)**: Conceptual 11-agent architecture with Crossref/arXiv/Scopus API adapters, autonomous Query Optimizer, PRISMA Auditor agent, and temperature-scaled confidence calibration—**not implemented as described**.
- **Deprecated / Removed**: `.taste-skill/direction.json` (`Geist` modern UI tokens); legacy `litlens/` prototype; pre-reorganization `slr_engine.workflow.*` flat module paths (still referenced inside archived `acceptance-scripts.zip`!).
