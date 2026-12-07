# Implications for `slr-engine`: Nested Knowledge

## Copy (Clean-Room Behavioral Adoption)
- **Living Review Snapshot Pinning (`Nest Versions`)** (`R-025`): Lets `slr-engine` freeze an immutable `SCR-13` synthesis snapshot while continuing incremental `SCR-03`/`SCR-04` living screening.
- **Built-in RoB 2 / ROBINS-I / JBI Appraisal + Stoplight Outputs** (`R-019`): High-value clinical/HTA gap in `slr-engine` (currently only 4-item `Tin cậy` in `rubric.py`).
- **Per-Source / Per-ISSN AI Usage Rights Matrix** (`R-026`): Clean, lightweight governance guard for publisher TDM compliance.
- **Public AI Model Cards & RAISE Disclosure** (`F-024`): Aligns directly with `slr-engine`'s `ai_evaluation_reports` & `EXP-06`/`EXP-07` honesty ethos.

## Avoid
- **Silent discard on screening mode switch** (`B-001`, `R-007`): Never drop un-adjudicated votes when toggling workflow profiles; archive with provenance.
- **Unreviewed `Apply` mode in Adaptive Smart Tags** (`R-016`): Violates `slr-engine`'s non-negotiable human-gated `ai_*` separation invariant! Always keep AI outputs in `ai_*` proposals until explicit human approval.
- **`<30` study / tables-only ceiling on quantitative extraction** (`B-002`, `R-018`) and `$295-$695/user/mo` commercial paywalls (`B-005`).

## Improve Beyond Nested Knowledge
- **Zero-cost local privacy & higher RoB/extraction rigor**: Independent replication (`SRC-028`) recorded NK RoB $\kappa = 0.18$ and annotation accuracy `58.6%`; `slr-engine` enforces normalized verbatim substring verification (`evidence.py`) and >=20% human evidence cross-check (`quality.py`).
