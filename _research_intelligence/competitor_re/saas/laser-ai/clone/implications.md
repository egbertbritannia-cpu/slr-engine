# Implications for `slr-engine`: Laser AI

## Copy (Clean-Room Behavioral Adoption)
- **SuperDeduper 4-tier confidence bucketing + lowest-pair cluster rule** (`R-003`): Directly upgrades `src/slr_engine/workflows/search/dedup.py` to cut manual dedup review load safely.
- **Promptless Screening Decision Logic decomposition** (`R-007`): Fits `slr_engine/workflows/protocol.py` + `screening/automation.py` pilot-gating cleanly—turning `IC-*`/`EC-*` into auditable per-criterion Yes/No/Unclear traces.
- **Relational arm/outcome/timepoint extraction subsections + AI acceptance-rate calibration** (`R-018`, `R-022`): Directly addresses flat-table rigidity in `evidence_values` (`SCR-07`) and provides empirical calibration telemetry (`EXP-07`).
- **Focus Mode hotkeys (`A`, `1-9`) & flashing PDF span navigation** (`R-012`, `R-020`): High-leverage UX boost for `SCR-04`/`SCR-05`/`SCR-07`.

## Avoid
- **RIS-only ingestion lock-in** (`B-001`): Keep `slr-engine`'s multi-format ingestion (OpenAlex, Semantic Scholar, CSV, RIS, BibTeX).
- **Irreversible automated distribution toggle** (`B-002`): Always allow safe workflow reconfiguration with full audit logs.
- **Strict `AuthorName-Year-Title.pdf` filename requirement** (`B-005`): Match PDFs by DOI/title text + fuzzy metadata in addition to filenames.

## Improve Beyond Laser AI
- **Local-first zero-cost privacy**: `slr-engine` runs locally on Windows + Ollama (`$0` vs `$3,000/project` or `$3,000/yr`), eliminating cloud PDF custody and publisher TDM transmission concerns (`BR-001`, `BR-006`).
- **Cryptographic SHA-256 anti-HARKing locks & SWT302 quality gates**: `slr-engine`'s immutable `protocol_versions`, blind 20% $\kappa$ cross-check, counter-evidence search, and `GAP-T/M/D/C` rigor exceed Laser AI's workflow gates.
