# Status: PICO Portal
Updated: 2026-12-06 · Session: s01 · Phase: 7 Close
Environment: L4 · Sandbox: None (L4 observe-only public docs & PMC papers) · Open ledger rows: 0

## Summary
- Covered: Full L4 reverse engineering of PICO Portal (`picoportal.org` / `picoportal.net`) across 15 features (`F-001`..`F-015`), 13 screens (`S-001`..`S-013`), 5 components (`C-001`..`C-005`), 5 flows (`FL-001`..`FL-005`), 8 entities (`E-001`..`E-008`), 15 Given/When/Then rules (`R-001`..`R-015`), 6 production barriers (`BR-001`..`BR-006`), `reviews.csv` (`18` verbatim peer-reviewed evaluation rows -> `feedback.md`), `fixes.md`, and `features.csv`.
- Not covered: Authenticated `.net` MVC/Razor UI DOM (`picoportal.net`), exact `ARCTIC` active-learning model hyperparameters (`Q-003`), and exact LLM prompt/model behind `Ask AI` (`Q-007`).
- Decide: Adopt PICO Portal's **PICO color-coded keyword highlighting + `Y/M/X` hotkeys + Auto-Advance** (`F-006`), **Domain + repeating Outcome Set/Tab extraction hierarchy** (`F-009`), and **Study-Type Triage** (`F-007`), while avoiding its Support-ticket Ask AI bottleneck (`B-002`) and slow/error-prone deduplication (`B-003`).

## Next actions
1. Maintain L4 boundary (do not create `picoportal.net` accounts unless user opens L1 trial).
2. Track `Q-001`..`Q-012` for any future L1 deep-dive.
3. Feed `fixes.md` and `features.csv` into M3 cross-product `UPGRADE_BLUEPRINT.md`.

## Needs human
- Optional L1 14-day Individual trial (`picoportal.org/individual/`) or institutional account if live DOM screenshots of `picoportal.net` are desired (`Q-001`).
- Legal note: `picoportal.org/privacy/` still ships `[insert your contact email or form link]` placeholder and Google AdSense DART cookie text (`[doc SRC-003]`).

## Blocked
- Authenticated UI screenshots (`S-003`..`S-013`): L4 observe-only prohibits signup/login.

## Last session
- Completed full L4 docs & PMC paper recon, `reviews.py` (`18` rows), `parity.py`, and `check-kb.mjs --closing`. See `log/2026-12-06-s01.md`.

## Residuals
- None (0 write actions taken; `sandbox/ledger.csv` has 0 rows).
