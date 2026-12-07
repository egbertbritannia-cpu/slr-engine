# Reference Fixtures — Elicit

No live authenticated sandbox runs were executed under L4 rules. Reference benchmarks and structural fixtures come from published vendor and independent evaluations:

1. **BioASQ Retrieval Evaluation (`elicit/elicit-paper-search-eval`)** `[doc SRC-027]`:
   - Dataset: `5,486` biomedical questions from BioASQ Task B.
   - Measured Elicit semantic/hybrid retrieval macro recall: `@10=0.390`, `@20=0.483`, `@50=0.603`, `@100=0.670`, `@200=0.708` vs OpenAlex keyword (`0.286..0.630`) and Semantic Scholar (`0.254..0.535`).
2. **4-Case SLR Search Comparison (`PMC12483133` / `cesm.70050`)** `[doc SRC-028]`:
   - 4 published systematic reviews replicated in Elicit Pro Review mode.
   - Measured sensitivity: `39.5%` average (`25.5%–69.2%`) vs `94.5%` (`91.1%–98.0%`) traditional searches; precision `41.8%` (`35.6%–46.2%`) vs `7.55%` (`0.65%–14.7%`).
3. **3-Review Platform Replication (`osf.io/cyu3m_v1`)** `[doc SRC-029]`:
   - Cross-tool comparison (Elicit, SciSpace, Nested Knowledge) across 3 contemporary SLRs: Elicit sensitivity `33.3%`, annotation accuracy `69.1%`, risk-of-bias agreement $\kappa = 0.04$.
4. **Adjunct SLR Replication (`10.64898/2026.10.02.26364621`)** `[doc SRC-030]`:
   - Search overlap `158 / 5,285` records; data extraction provided helpful cited info for `85%` of fields; total workflow time `3.16 hours`.
5. **OpenAPI v2 Schema Fixture (`elicit_openapi.json`)** `[doc SRC-003]`:
   - Complete request/response payload schemas for `PaperSearchRequest`, `SystematicReviewSessionDetail`, `AgentSessionDetail`, `Routine`, `LibrarySource`, `Project`, `GetUsageResponse`.
