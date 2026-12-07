# Clone PRD: Laser AI Clean-Room Takeaways for `slr-engine`

Target market: Local-first Windows academic & SWT302 SLR teams (`00-charter.md`).

## Launch Blockers & Early-Start Items (`clone/barriers.md`)
- `BR-007` Clean-room IP discipline (no copied code/prompts/UI).
- `BR-006` Per-paper/source "AI disabled (manual-only)" license compliance toggle.
- `BR-001` & `BR-004` bypassed cleanly by `slr-engine`'s local-first Windows SQLite + loopback Ollama architecture.

## Prioritized Capabilities to Adopt Clean-Room
1. **4-Tier Deduplication Confidence Buckets (`F-004`, `R-003`)**: Upgrade `workflows/search/dedup.py` beyond binary `DOI auto` vs `RapidFuzz >= 92` into multi-field similarity scoring (`Title`, `DOI`, `Authors`, `Journal`, `Volume`, `Pages`, `Abstract`) with lowest-pairwise cluster bucketing (`Very High`, `High`, `Medium`, `Low/Mixed`) and side-by-side field diffs (`✔`/`✖`).
2. **Living-Review Screening Protection (`F-019`, `R-006`)**: Prevent new search batch deduplication from marking already-screened primaries as duplicates.
3. **Promptless Screening Decision Logic Tree (`F-006`, `R-007`)**: Add a human-reviewed structured IC/EC decision tree generator (`qwen3.5:4b`) that maps each criterion (`Yes`/`No`/`Unclear`) to explicit `EC-*` codes before `SCR-04`/`SCR-05` batch AI execution.
4. **Relational Multi-Arm/Outcome Extraction (`F-014`, `R-018`)**: Extend `evidence_values` beyond flat 10-column rows to support repeating `arm`, `outcome`, and `timepoint` subsections with cooperative fields (`name`, `measure`, `value`, `variance_type`, `variance`).
5. **AI Suggestion Acceptance Telemetry (`F-018`, `R-022`)**: Surface per-field acceptance/modification/rejection rates on `SCR-07` from `ai_extraction_proposals` vs `evidence_values`.
6. **Focus Mode Hotkeys & Flexible Pivot Analysis (`F-009`, `F-021`)**: Add `A`/`1-9` keyboard triage in `SCR-04` and interactive group-by/freeze/CSV export in `SCR-07`/`SCR-10`.
