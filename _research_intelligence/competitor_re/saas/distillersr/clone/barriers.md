# Clean-Room Clone & Adoption Barriers: DistillerSR

### BR-001 Prohibitive Institutional Gatekeeping on API, Classifiers & LitConnect
- **Observation**: While Student tier (`$19.95/mo`) allows 1 project, **LitConnect** costs `$194/mo` (`Research Project`), **JSON Import/Export** & **RightFind** require `Departmental`, and **API Integration**, **SSO**, and **AI Classifiers** are locked to `Institutional`/`Corporate` custom quotes (`[doc SRC-001]`, `[doc SRC-002]`). No free trial is offered (`[doc SRC-008]`).
- **Implication for `slr-engine`**: Exposing local SQLite/JSON/CSV import-export, active learning, and local APIs with zero per-seat fees undercuts enterprise lock-in immediately.

### BR-002 Steep Setup & Reference-Allocation Complexity
- **Observation**: Academic evaluators (`PMC12947929`) and Reddit users (`r/PhD`, `r/AskAcademia`) flag steep learning curves, opaque Reference Allocation Filters causing "missing uploaded references" anxiety, and reliance on support chatbots (`[doc SRC-009]`, `[doc SRC-010]`, `[doc SRC-013]`).
- **Implication for `slr-engine`**: Keep `SCR-02` / `SCR-03` accounting transparent (`total imported = deduplicated + duplicates + queued`) with zero hidden allocation filters.

### BR-003 Enterprise Cloud Lock-in & >60-Day Lapse Risk
- **Observation**: ToS Sec 3.4 removes forward compatibility guarantees after 60 days of lapsed subscription, and regulatory/academic users worry about uploading unpublished full-text manuscripts to cloud servers (`[doc SRC-004]`, `[doc SRC-014]`).
- **Implication for `slr-engine`**: Local SQLite `WAL` files (`user_version = 19`) remain readable forever with zero subscription expiration.

### BR-004 Closed Enterprise Compliance vs Open Local Auditability
- **Observation**: FDA 21 CFR Part 11 / CuratorCR / MCP features serve pharma/medtech enterprise budgets (`[doc SRC-003]`), leaving solo or university researchers without lightweight compliance audit logs.
- **Implication for `slr-engine`**: Build on existing SHA-256 protocol/snapshot locks and `audit/*.json` exports to provide deterministic auditability locally.
