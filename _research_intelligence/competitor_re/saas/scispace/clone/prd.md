# Clone PRD — Selective Adoption of SciSpace Patterns into `slr-engine`

## Objective
Adopt SciSpace's most genuinely valuable researcher workflow feature—**bounding-box equation/table PDF snipping & local explanation (`F-007`)** and **multi-database query translation (`F-004`)**—while strictly avoiding SciSpace's documented SLR failure modes (`osf.io/cyu3m_v1` export failures, `PMC13134821` retracted-paper blindness, fabricated statistics, and credit-burn billing traps) `[doc SRC-011]` `[doc SRC-012]` `[doc SRC-016]`.

## High-Value Target Capabilities
1. **PDF Equation & Table Region Snipping (`F-007` / `R-008`)**: Allow `SCR-05`/`SCR-07` PDF viewer users to crop an equation or table region into a local multimodal Ollama vision call or table extractor, writing proposals strictly into `ai_*` tables with source page/bbox provenance.
2. **Multi-Database Query Formatter (`F-004` / `R-005`)**: Extend `boolean_ast.py` (`workflows/search/`) to export syntax-adapted queries for PubMed, Google Scholar, and arXiv alongside OpenAlex/S2 runs.
3. **Retraction Hygiene Gate (Anti-SciSpace Safeguard, `R-006`)**: Add mandatory Retraction Watch / CrossRef / OpenAlex `is_retracted` warning badges before synthesis (`SCR-03` / `SCR-10`) so `slr-engine` never commits SciSpace's `>40%` retracted-citation error rate `[doc SRC-012]`.
4. **Deterministic Zero-Fee Export Integrity (Anti-SciSpace Safeguard, `R-018` / `R-019`)**: Keep all CSV/JSON/PRISMA/evidence-bundle exports (`exporting.py`, `SCR-13`) `$0`, unlimited, and schema-verified in CI.
