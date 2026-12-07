# Fixes & Roadmap Response — SciSpace (`feedback.md` Synthesis)

Based on `feedback.md` (`49` verbatim reviews across `trustpilot`, `hacker-news`, and `peer-reviewed-paper`, `43` with star ratings):

## Prioritized Fixes vs SciSpace User & Evaluation Pain Points
1. **Price, Paywalls, Credit Drain & Billing Traps (`feedback.md` Hate #1 `45%`, #2 `31%`, #3 `29%`, #6 `2%`)**:
   - *Fix in `slr-engine`*: Keep `slr-engine` 100% local-first on Ollama (`core/ollama.py`) with `$0` per-query/per-export token cost, zero credit reset traps, and zero paywalled exports (`exporting.py`).
2. **Critical SLR Data Export Failures (`feedback.md` Requests #2 + `osf.io/cyu3m_v1`)**:
   - *Fix in `slr-engine`*: Maintain strict integration-tested CSV/JSON/PRISMA exports (`SCR-13`, `exporting.py`) backed by `SHA-256` immutable snapshots (`snapshot.py`) and add `RIS`/`BibTeX` export support so systematic reviewers never lose extracted datasets.
3. **Retracted Literature Omissions & Statistical Fabrication (`feedback.md` Hate #4 & #5 + `PMC13134821` + `68f6d37c...`)**:
   - *Fix in `slr-engine`*: Keep `evidence.py`'s mandatory normalized verbatim substring verification on non-`N/A` claims and add explicit OpenAlex/CrossRef `is_retracted` status warnings during ingest (`SCR-03`) and synthesis (`SCR-10`).
4. **PDF Paywall Gaps (`feedback.md` Hate #7 + `6af032e6...`)**:
   - *Fix in `slr-engine`*: Document clearly that OA Unpaywall fetch (`documents.py`) does not include publisher subscriptions, and provide streamlined local institutional PDF folder / EZProxy ingest (`SCR-05`).
5. **High-Value Adoption — Math & Table PDF Bounding-Box Snipping (`feedback.md` In Their Own Words + `33750468`)**:
   - *Fix in `slr-engine`*: Add an optional bounding-box region cropper inside `SCR-05`/`SCR-07` feeding local Ollama vision/OCR so researchers get SciSpace Copilot's prized equation/table explanation UX without cloud billing lock-in.
