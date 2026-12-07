# Current Research & Engineering Blockers (`[VERIFIED]`)

1. **B1 — Absence of Human Domain Annotators & Signoff (`HIGH` — Scientific)**:
   - *Evidence*: `real-rq-validation.json` (`human_signoff: false`), `completion-audit.json` (`real_holdout_quality: "unmeasured"`).
   - *Impact*: Blocks publishing `EXP-05` as a human-validated SLR and blocks running `EXP-07` real-corpus holdout AI evaluation.
2. **B2 — Paywalled Full-Text Attrition (`HIGH` — Corpus Coverage)**:
   - *Evidence*: `artifacts/test-runs/20261205/real-pdf-attempts.json` (`4 / 7` V1-retained papers marked `V2 UNAVAILABLE` across Springer, IEEE, ACM, CVF).
   - *Impact*: Caps `DS-03` included studies at `N = 3`, below SWT302 Week 7's `P1 >= 12` requirement.
3. **B3 — External Literature API Rate Limits & Credentials (`MEDIUM` — Ingestion)**:
   - *Evidence*: `cached-source-provenance.json` (Semantic Scholar HTTP `429`), `source_adapters.py` (OpenAlex multi-page cursor pagination requires `OPENALEX_API_KEY`).
4. **B4 — Small Local Model (`qwen3.5:4b`) Semantic Grounding Ceiling (`MEDIUM` — AI Quality)**:
   - *Evidence*: `real-rag-quality.json` (`1 / 5` claims supported; `4 / 5` misattached RoBERTa or overall mean quotes to category-specific claims).
5. **B5 — Bit-Rotted Acceptance Scripts (`LOW` — Reproducibility)**:
   - *Evidence*: `artifacts/test-runs/20261205/acceptance-scripts.zip` (`14/16` scripts import deleted `slr_engine.workflow.*` namespace and hardcode port `11435`).
