# Architectural & Methodological Decision Log (`[VERIFIED]`)

| ID | Decision | Rationale | Source Evidence |
|---|---|---|---|
| **DEC-01** | **Local-First SQLite (`WAL`) + Separate Polling Worker** over FastAPI/Celery/Redis | Zero external server setup on student/researcher Windows laptops; crash recovery via 300s SQLite job leases. | `core/store.py`, `core/jobs.py`, `2026-12-04-slr-engine-mvp-design.md` |
| **DEC-02** | **Strict Proposal-vs-Official Table Separation (`ai_*` vs official SLR tables)** | Prevents small local LLM hallucinations or silent errors from corrupting PRISMA counts or evidence matrices. | `core/schema.py`, `2026-12-04-slr-ai-upgrade-design.md` |
| **DEC-03** | **Canonical JSON `SHA-256` Locking on Protocols, Snapshots & `ai_evaluation_sets`** | Eliminates HARKing, post-hoc prompt tuning on holdout papers, and silent export tampering. | `workflows/protocol.py`, `reporting/snapshot.py`, `ai/evaluation/evaluation_sets.py` |
| **DEC-04** | **Classic Macintosh System 7 Offline Pixel Shell (`SCR-00`..`SCR-13`)** superseding `.taste-skill` | High-contrast monochrome/platinum research ledger aesthetic with 100% bundled local `.ttf` fonts and zero CDN requests. | `docs/screen-spec.md`, `src/slr_engine/ui/mac/` |
| **DEC-05** | **Repository Reorganization (`src/slr_engine/{core,workflows,ai,ui}`)** & removal of `litlens/` | Replaced flat `workflow/` modules with domain-layered packages while preserving `ai17-workspace.zip` DB compatibility. | `docs/maintenance/2026-12-05-repository-reorganization.md` |
| **DEC-06** | **Honest Negative Reporting in `ai.11` / `EXP-06` (`claim_support = 0.20`, `real_holdout_quality = unmeasured`)** | Refused to conflate synthetic `1.0` test metrics or substring quote checks with real semantic model quality. | `docs/acceptance/2026-12-05-ai11-acceptance.md`, `completion-audit.json` |
