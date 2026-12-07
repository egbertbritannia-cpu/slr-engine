# Clone PRD: Nested Knowledge Clean-Room Takeaways for `slr-engine`

Target market: Local-first Windows academic & SWT302 SLR teams (`00-charter.md`).

## Launch Blockers & Early-Start Items (`clone/barriers.md`)
- `BR-007` Clean-room IP & GPL `RoboPICO` firewall (never copy code/prompts).
- `BR-006` Per-source / per-ISSN `AI/ML Use` permission flags (`Usage Rights` pattern).
- `BR-001`, `BR-002`, `BR-005` bypassed cleanly by local-first Windows SQLite + Ollama architecture.

## Prioritized Capabilities to Adopt Clean-Room
1. **Nest Version Pinning (`F-020`, `R-025`)**: Allow `slr-engine` `snapshots` (`SCR-13`) to be pinned as the active read-only `SCR-10` Synthesis baseline while living-review searches continue in `SCR-03`/`SCR-04`.
2. **Built-in RoB 2 / ROBINS-I / JBI Checklists & Stoplight Matrix (`F-014`, `R-019`)**: Extend `study_rubrics` (`synthesis/rubric.py`, `SCR-07`) beyond the 4-item SWT302 `Tin cậy` rubric to support standard Cochrane RoB 2 & ROBINS-I domain checklists + stoplight table export.
3. **Scheduled Living Search & PubMed/EuropePMC/CT.gov Adapters (`F-001`, `R-001`)**: Expand `source_adapters.py` (`OpenAlex` + `Semantic Scholar`) to include PubMed E-utilities, EuropePMC, and ClinicalTrials.gov with incremental date-window re-runs.
4. **Per-Source / Per-ISSN AI Usage Rights Gate (`F-023`, `R-026`)**: Add clean-room `ai_ml_allowed` policy metadata on `source_runs`/`papers` so restricted publisher content stays manual-only.
5. **Dual Screening Live Kappa & `Any`/`Exact`/`Shared` Auto-Adjudicate (`F-010`, `R-013`, `R-014`)**: Surface live pairwise $\kappa$ directly inside `SCR-08` (not only CSV cross-check packets) and support hierarchical exclusion-reason auto-adjudication.
6. **Transparent AI Model Cards & RAISE Disclosure (`F-024`)**: Surface empirical `EXP-06`/`EXP-07` recall/precision/calibration metrics directly in `SCR-13` methodology bundle exports.
