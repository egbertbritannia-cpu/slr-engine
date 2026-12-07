# PRD (Clean-Room Clone Guidance): CADIMA

Target: Local-first Windows SLR workbench (`slr-engine`). Focus on high-value deterministic features from CADIMA while avoiding its rigidity (`B-002`, `B-003`, `B-007`).

1. **Adopt**: Offline `.xlsx` extraction round-trip (`F-009`), explicit `1:N` Article-to-Study split (`F-008`), pre-screening Cohen's $\kappa$ pilot gating (`F-006`), co-displayed extracted columns during Critical Appraisal (`F-010`), and `.docx`/`.xlsx` PRISMA exports (`F-011`).
2. **Avoid**: Restricting imports to RIS `.txt` only (`B-002`), locking team membership across screening stages (`B-003`), silent data loss on criteria edits (`B-007`), and omitting AI active-learning prioritization (`B-005`).
