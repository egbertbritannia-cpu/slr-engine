# Implications for `slr-engine`: CADIMA

## Copy (Clean-Room)
- **Offline `.xlsx` Extraction Round-Trip (`F-009`, `C-005`)**: `slr-engine` currently extracts in `SCR-07` UI or CSV evidence audit; adding a structured `.xlsx` export + validated re-import unlocks offline team extraction.
- **Article-to-Study (`1:N`) Cardinality (`F-008`, `E-006`)**: `slr-engine` currently extracts evidence keyed 1:1 per `paper_id` in `evidence_values`; supporting multiple `studies` per `paper_id` fixes multi-trial papers.
- **PRISMA `.docx` + `.xlsx` Bundle (`F-011`)**: `slr-engine` exports JSON/ZIP (`SCR-13`); adding `.docx` PRISMA diagram and `.xlsx` sheets matches publication workflows.

## Avoid
- **RIS-only Import (`B-002`)**: Keep `slr-engine`'s broader OpenAlex + Semantic Scholar + CSV + RIS + BibTeX ingestion.
- **Rigid Stage-Locked Teams (`B-003`) & Criteria-Edit Data Wipe (`B-007`)**: Never wipe screening history on protocol/criteria versioning (`slr-engine` already protects via immutable `protocol_versions`!).

## Improve
- Pair CADIMA's methodological step-gating with `slr-engine`'s local Ollama active learning (`active_learning.py`) and verbatim quote verification (`evidence.py`), solving `B-005` while keeping zero subscription cost.
