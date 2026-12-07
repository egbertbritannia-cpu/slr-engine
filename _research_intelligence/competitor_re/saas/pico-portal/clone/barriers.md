# Production barriers: PICO Portal

Clone target market: see `00-charter.md`.
Not legal advice. A legal reading without a source is `[inf]` with a question for counsel in `questions.md`.

## Summary

| Barrier | Category | Severity | Market weight | Blocks | Lead time |
|---|---|---|---|---|---|
| BR-001 | Cloud auth, privacy/DPA & 8-role RBAC | blocks feature | important | F-001, F-003, F-013 | 3–6 weeks |
| BR-002 | Third Iron LibKey institutional license | blocks feature | important | F-007 | 4–8 weeks |
| BR-003 | Multi-level Domain/Set/Tab UI & hotkey UX | adds lead time | required to sell | F-006, F-008, F-009 | 2–4 weeks |
| BR-004 | Deduplication accuracy vs latency tuning | adds lead time | required to sell | F-005, F-006 | 2–3 weeks |
| BR-005 | Cloud LLM batch cost (why Ask AI is gated) | adds cost | required to sell | F-010, F-014 | 1–2 weeks |
| BR-006 | Citation graph & KDIGO/COKA institutional trust | moat | important | F-002, F-004, F-011, F-012, F-015 | N/A |

### BR-001 Enterprise RBAC, privacy/DPA compliance & security disclosure
- Category: certifications buyers require / regulation
- Blocks: F-001, F-003, F-013
- Gatekeeper: Institutional IRB/IT security reviews (`PMC9327594` flagged opaque storage/backup)
- Severity: blocks feature
- Market weight: important
- What it takes: Clean GDPR/DPA disclosures (avoiding `SRC-003` placeholder bugs), data-residency guarantees, and 8-role RBAC.
- Mitigation: `slr-engine` keeps 100% of data local on the researcher's Windows machine (`SLR_ENGINE_DATA`), eliminating cloud DPA blockers.
- Evidence: [doc SRC-003], [doc SRC-007], [doc SRC-012]

### BR-002 Institutional LibKey (Third Iron) API partnership
- Category: permissioned integration
- Blocks: F-007
- Gatekeeper: Third Iron / university library subscriptions
- Severity: blocks feature
- Market weight: important
- What it takes: Commercial LibKey API agreement and institutional tenant mapping.
- Mitigation: `slr-engine` uses free Unpaywall/arXiv OA PDF auto-fetch + local PDF upload (`SCR-05`).
- Evidence: [doc SRC-006], [doc SRC-009]

### BR-003 Hierarchical Domain/Set/Tab schema & rapid screening UX
- Category: infrastructure and operating cost
- Blocks: F-006, F-008, F-009
- Gatekeeper: Complex nested form state + keyboard-first screening responsiveness
- Severity: adds lead time
- Market weight: required to sell
- What it takes: Supporting study-type `Domains`, repeating outcome `Sets`/`Tabs`, PICO color highlights, and `Y`/`M`/`X` hotkeys.
- Mitigation: Add PICO regex highlighter + hotkeys in `slr-engine` `SCR-04` and repeating outcome rows in `SCR-07`.
- Evidence: [doc SRC-009], [doc SRC-010]

### BR-004 High-recall, low-latency deduplication
- Category: infrastructure and operating cost
- Blocks: F-005, F-006
- Gatekeeper: Algorithmic blocking precision (`PMC13732358`: PICO Portal took 61 min mean & missed 136 dupes)
- Severity: adds lead time
- Market weight: required to sell
- What it takes: Fast deterministic+fuzzy blocking (`bib-dedupe`/ASySD-style) rather than slow semi-automated passes.
- Mitigation: `slr-engine` `workflows/search/dedup.py` runs locally in SQLite without web queue bottlenecks.
- Evidence: [doc SRC-014]

### BR-005 Cloud LLM inference cost driving manual Ask AI gating
- Category: infrastructure and operating cost
- Blocks: F-010, F-014
- Gatekeeper: Cloud LLM token bills (forcing PICO Portal to gate `Ask AI` behind Support requests)
- Severity: adds cost
- Market weight: required to sell
- What it takes: Self-serve LLM batch queue with predictable local/API cost.
- Mitigation: `slr-engine` already provides **self-serve** queued local Ollama worker jobs (`v2_page`, `evidence_page`, `critic_evidence`) at $0 token cost!
- Evidence: [doc SRC-002], [doc SRC-010]

### BR-006 Biomedical guideline & KDIGO/Johns Hopkins validation moat
- Category: data, content and network effects
- Blocks: F-002, F-004, F-011, F-012, F-015
- Gatekeeper: Published clinical guideline credibility (`KDIGO 2024`, `COKA`)
- Severity: moat
- Market weight: important
- What it takes: Published prospective sensitivity/recall benchmarks on real clinical reviews.
- Mitigation: Closes `EXP-07` in `slr-engine` via `ai_evaluation_sets` real-corpus benchmarks.
- Evidence: [doc SRC-004]
