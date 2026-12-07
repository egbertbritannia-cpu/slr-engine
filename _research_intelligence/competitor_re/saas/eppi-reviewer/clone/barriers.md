# Clean-Room Clone & Adoption Barriers: EPPI-Reviewer

### BR-001 Per-Review Collaboration Tax & Read-Only Lockout
- **Observation**: While solo work costs `£10/mo`, sharing a review costs `£35/mo` per review plus `£10/mo` per seat (+20% VAT); letting a subscription lapse locks reviews into read-only mode (`[doc SRC-001]`), a barrier flagged in `PMC6958795` and Reddit (`[doc SRC-009]`, `[doc SRC-012]`).
- **Implication for `slr-engine`**: Zero-cost local collaboration via CSV/JSON blind packets (`crosscheck.py` + `team_import.py`) never freezes a review behind expired billing.

### BR-002 High Learning Curve & Complex UI Taxonomy
- **Observation**: Evaluators in `PMC6958795` and `PMC12947929` report slow video-dependent onboarding, non-intuitive screen flow, and high complexity relative to Covidence/Rayyan (`[doc SRC-009]`, `[doc SRC-010]`).
- **Implication for `slr-engine`**: Keep `SCR-00`..`SCR-13` sequential Classic Mac linear guidance while adopting EPPI-Reviewer's clean radio-code constraints (`V6.18.1.0`).

### BR-003 Infrastructure Latency & Lack of Public Customer API
- **Observation**: Centralized SQL Server deduplication bottlenecks (`[doc SRC-006]`) and newly added `V6.18.1.0` API/Visualiser rate limits (`[doc SRC-004]`) highlight shared multi-tenant limits, with no public customer OpenAPI spec.
- **Implication for `slr-engine`**: Local SQLite `WAL` runs zero-latency on the researcher's SSD with zero rate limits.

### BR-004 `FSL-1.1-MIT` License Firewall on ER4 Codebase
- **Observation**: `EPPI-Centre/ER4` uses `FSL-1.1-MIT`, prohibiting commercial competing reuse for 2 years (`[doc SRC-008]`), and ML/`EPPI-Mapper` stay closed.
- **Implication for `slr-engine`**: Clean-room Python/SQLite implementation from public docs avoids all license taint cleanly.
