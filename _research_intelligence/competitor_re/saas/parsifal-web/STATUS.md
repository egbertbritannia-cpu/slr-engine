# Status: Parsifal
Updated: 2026-12-06 · Session: s01 · Phase: 7 Close
Environment: L4 · Sandbox: None (L4 observe-only public docs & GitHub issues) · Open ledger rows: 0

## Summary
- Covered: Full L4 reverse engineering of Parsifal hosted web UX (`parsif.al` v2.2.1) across 13 features (`F-001`..`F-013`), 12 screens (`S-001`..`S-012`), 5 components (`C-001`..`C-005`), 5 flows (`FL-001`..`FL-005`), 8 entities (`E-001`..`E-008`), 14 Given/When/Then rules (`R-001`..`R-014`), 6 production barriers (`BR-001`..`BR-006`), `reviews.csv` (`37` verbatim rows -> `feedback.md`), `fixes.md`, and `features.csv`.
- Not covered: Authenticated interactive DOM inspection behind `parsif.al/login/` (which also suffered ongoing `HTTP 500` outages in Nov 2026 `[doc SRC-009]`).
- Decide: Prioritize clean-room adoption of typed extraction validation (`F-005`), weighted QA cutoff scoring (`F-004`), and raw BibTeX paste (`F-006`), while strictly preventing Parsifal's cascade data-wipe (`B-002`) and duplicate-record export crash (`B-001`).

## Next actions
1. Keep clean-room boundary intact (behavior-only specs, no code reuse from `vitorfs/parsifal`).
2. Monitor `Q-001`..`Q-010` if hosted `parsif.al` maintenance resumes.
3. Feed `fixes.md` and `features.csv` into M3 cross-product synthesis.

## Needs human
- None required for L4 scope; hosted `parsif.al/login/` was returning `HTTP 500` in user reports as of Nov 2026 (`SRC-009`).

## Blocked
- Authenticated UI screenshots (`S-003`..`S-012`): L4 observe-only prohibits logging in, plus live login endpoint reported `HTTP 500` (`SRC-009`).

## Last session
- Completed full L4 web UX recon, `reviews.py` (`37` rows), `parity.py`, and `check-kb.mjs --closing`. See `log/2026-12-06-s01.md`.

## Residuals
- None (0 write actions taken; `sandbox/ledger.csv` has 0 rows).
