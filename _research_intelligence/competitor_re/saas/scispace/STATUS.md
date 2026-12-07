# Status: SciSpace
Updated: 2026-12-06 · Session: s01 · Phase: 7 Close
Environment: L4 · Sandbox: None (L4 observe-only public primary docs, Trustpilot, HN, and academic evals) · Open ledger rows: 0

## Summary
- Covered: Full L4 reverse engineering of SciSpace (`scispace.com/pricing`, SLR/Copilot/Lit Review/AI Writer/Detector/Developer API/Refund policy docs, 35+ Trustpilot reviews, HN threads, and 5 peer-reviewed evaluation studies): F-001..F-022, S-001..S-012, C-001..C-008, FL-001..FL-006, R-001..R-024, E-001..E-011, BR-001..BR-007.
- Not covered: Live authenticated SPA DOM, exact per-agent credit cost tables, and internal Developer API OpenAPI schemas behind Early Access (`Q-001`..`Q-010`).
- Decide: Adopt Copilot's equation/table region snipping (`F-006`) inside local PyMuPDF/OCR reader while enforcing `slr-engine`'s deterministic export integrity (`exporting.py`), retraction hygiene, and zero-credit local Ollama privacy.

## Next actions
1. Feed `features.csv` and `fixes.md` into M3 cross-product synthesis.
2. Keep `Q-001`..`Q-010` open unless a future L1 authenticated sandbox is authorized.
3. Re-check `scispace.com/pricing` and Developer API public docs if >6 months elapse.

## Needs human
- Optional L1 authenticated inspection inside SciSpace SLR & Export modal if exact CSV/RIS export truncation bugs (`SRC-011`) or credit formulas (`Q-002`) need live reproduction.

## Blocked
- Live `/terms` HTML scraping on `scispace.com`: blocked by AWS WAF CAPTCHA challenge; policy details reconstructed via public search index (`SRC-009`) and user-quoted excerpts (`SRC-016`).

## Last session
- Completed full L4 recon, screens, components, flows, business rules, data model, AI/provenance & credit-trap deep dives, barriers, `features.csv`, 49-row `reviews.csv`, `feedback.md`, and `fixes.md`. See `log/2026-12-06-s01.md`.

## Residuals
- None (`sandbox/ledger.csv` has 0 rows).
