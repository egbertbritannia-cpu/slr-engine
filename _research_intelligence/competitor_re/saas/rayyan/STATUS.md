# Status
Updated: 2026-12-06
Open ledger rows: 0

## Summary
- Environment level: L4 observe-only (public docs, pricing, ToS, official `rayyan-python-sdk` & `rayyan-api-docs` repos, `rayyanR` GitHub issues, PMC usability papers, and 85 verbatim user reviews).
- Defined: 8 screens (`S-001`..`S-008`), 4 components (`C-001`..`C-004`), 4 flows (`FL-001`..`FL-004`), 7 entities (`E-001`..`E-007`), 13 business rules (`R-001`..`R-013`), 16 features (`F-001`..`F-016`), 4 barriers (`BR-001`..`BR-004`), 6 findings (`B-001`..`B-006`), 4 open questions (`Q-001`..`Q-004`), and 15 sources (`SRC-001`..`SRC-015`).
- Verified user pain data: `reviews.csv` holds 85 real reviews across 3 sources (`github-issues`, `peer-reviewed-paper`, `reddit`); `reviews.py` exit 0 produced `feedback.md`.

## Next actions
1. Run `check-kb.mjs --closing` and `parity.py` to confirm zero schema or reference errors.
2. Feed prioritized gaps from `fixes.md` and `clone/implications.md` into `slr-engine` backlog (keyboard hotkeys, keyword highlight facets, graphical PRISMA diagram, RoB 2 / NOS templates, bulk import rollback).

## Needs human
- Optional L1/L2 live UI inspection only if future work requires visual pixel tokens or exact HTTP status codes beyond `rayyan-python-sdk` (respecting ToS boundaries).

## Blocked
- Authenticated UI screenshots, live S3 upload latency, and internal `LlmBotsLoader::SUPPORTED_MODELS` full list remain closed/unobserved under L4 mode (`Q-001`..`Q-004`).
