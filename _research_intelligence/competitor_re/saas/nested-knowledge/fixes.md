# Fixes & Competitive Takeaways: Nested Knowledge

> **Sample honesty note**: Trustpilot returned `0` reviews for `nested-knowledge.com` and G2 returned an empty Cloudflare-protected page (untouched per L4 rules). `reviews.csv` therefore holds `5` verbatim peer-reviewed comparative evaluation / retraction / replication records (`peer-reviewed-paper`, `reviews.py` exit `0`, thin single-source sample). Findings below combine `feedback.md` with documented platform limitations in `findings.md` (`B-001`..`B-008`).

## What users hate
1. **Quantitative MA extraction & system limitations (thin)** — `2` records across `1` source (`peer-reviewed-paper`): *"Nested Knowledge’s quantitative data extraction feature could not be applied to our reviews due to its system limitations."* (`https://doi.org/10.31222/osf.io/cyu3m_v1`), corroborated by the `<30` studies and full-text-tables-only restriction (`B-002`, `R-018`).
2. **Low Risk-of-Bias / Critical Appraisal AI agreement (thin)** — `1` record across `1` source (`peer-reviewed-paper`): *"Agreement of risk of bias evaluations with the original reviews was low for both Elicit (mean κ = 0.04) and Nested Knowledge (mean κ = 0.18)."* (`https://doi.org/10.31222/osf.io/cyu3m_v1`), matching NK's own SCA model card (`SIGN = 0.30`, `JBI = 0.52`, `RoB2 = 0.60`, `B-004`).
3. **Inconsistent annotation accuracy across reviews & tag types (thin)** — `1` record across `1` source (`peer-reviewed-paper`): *"Mean percentage of overall correct annotations was 69.1% for Elicit and 58.6% for Nested Knowledge, but there was substantial variation between reviews and type of annotations."* (`https://doi.org/10.31222/osf.io/cyu3m_v1`).
4. **Steep commercial pricing & free-tier collaboration block** (`B-005` — `SRC-015`, `SRC-025`): `$295/user/mo` (Business Essentials) and `$695/user/mo` (Enterprise for AST/Robot Screener/Nest Versioning), with collaboration disabled on the free Nest.
5. **Destructive mode-downgrade behavior** (`B-001` — `SRC-007`): Switching back from Dual Screening discards un-adjudicated individual reviewer decisions.

## What is missing
- **Scalable quantitative extraction (>30 studies, narrative text + tables)**: Current SMAE breaks above 29 studies or when numeric outcomes appear only in prose (`B-002`).
- **Independent, conflict-of-interest-free validation evidence**: Highlighted by the Cochrane COI retraction (`https://doi.org/10.1002/cesm.70086`) and independent OSF replication (`https://doi.org/10.31222/osf.io/cyu3m_v1`).
- **Local/offline execution & affordable individual access**: `$295–$695/mo` vs `slr-engine`'s `$0` local-first stack.

## What is unsolved
- **Reliable automated RoB 2 / Critical Appraisal**: Both NK SCA ($\kappa = 0.18$ independent, $0.30$–$0.60$ internal) and peers struggle with implicit methodological bias judgments (`B-003`, `B-004`).
- **Unreviewed AI auto-apply (`AST Apply` & `Smart Screener Thresholding`)** creates methodological audit risk if teams bypass verification (`R-011`, `R-016`).

## Top Clean-Room Takeaways for `slr-engine`
1. **Adopt `Nest Versions` Snapshot Pinning (`F-020`, `R-025`)**: Pin `SCR-13` snapshots as the active `SCR-10` synthesis view during living updates (size `M`).
2. **Add RoB 2 / ROBINS-I / JBI checklists + Stoplight table (`F-014`, `R-019`)** to `workflows/synthesis/rubric.py` & `SCR-07` (size `M`).
3. **Add PubMed / EuropePMC / ClinicalTrials.gov adapters (`F-001`, `R-001`)** to `workflows/search/source_adapters.py` (size `M`).
4. **Add per-source / per-ISSN `AI/ML Usage Rights` gate (`F-023`, `R-026`)** so restricted publisher articles stay manual-only (size `S`).
5. **Never imitate `AST Apply` or `Thresholding` auto-writes**—preserve `slr-engine`'s strict human-gated `ai_*` separation and verbatim substring checks (`evidence.py`).
