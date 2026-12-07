# Fixes & Roadmap Response — Elicit (`feedback.md` Synthesis)

Based on `feedback.md` (`12` verbatim records across `trustpilot`, `hacker-news`, `peer-reviewed-paper` — thin sample `< 30`, read directionally alongside empirical evals `[doc SRC-028]`..`[doc SRC-033]`):

## Prioritized Fixes vs Elicit User & Evaluation Pain Points
1. **Low Search Sensitivity (`33.3%–39.5%`) & Unpinned Non-Determinism (`SRC-028`, `SRC-029`, `SRC-030`)**:
   - *Fix in `slr-engine`*: Keep `slr-engine` anchored to deterministic Boolean + multi-source OpenAlex/S2/RIS import + backward/forward snowballing (`source_adapters.py`, `boolean_ast.py`, `snowball.py`) locked under `SHA-256` `protocol_versions` rather than relying on semantic top-$k$ search alone.
2. **Data Extraction Rigidity, Missing Quantitative Synthesis & Low RoB Agreement ($\kappa = 0.04$) (`feedback.md` Rank #1 & #5)**:
   - *Fix in `slr-engine`*: Maintain unlimited custom extraction columns locally (`extraction.py`) with strict normalized verbatim substring verification (`evidence.py`), and keep Risk of Bias / Tin Cậy rubric assessments (`rubric.py`) human-gated rather than trusting autonomous RoB scoring.
3. **Full-Text PDF Retrieval & Stage-2 Exclusion Provenance (`feedback.md` Rank #2)**:
   - *Fix in `slr-engine`*: Preserve Elicit's strength—require verbatim quote grounding (`evidence.py`) on *both* Stage-2 full-text exclusions (`SCR-05`) and extracted values (`SCR-07`), and add optional local EZProxy/browser-folder ingest to `documents.py` (`F-016`).
4. **Opaque Credit Burn & Slow Agent Latency (`feedback.md` Rank #3 + hand-read Trustpilot)**:
   - *Fix in `slr-engine`*: Zero cloud token fees via local Ollama (`core/ollama.py`), plus explicit progress gauges and checkpointed lease pause/resume (`core/jobs.py`) so interrupted local batches never lose progress or burn paid credits.
5. **Retraction Hygiene Gap (`F-004` / `R-003`)**:
   - *Fix in `slr-engine`*: Adopt Elicit's `exclude_retracted` corpus filter metadata check in `source_adapters.py` / `dedup.py` (`SCR-03`) before screening starts.
