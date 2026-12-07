# Production barriers: Silvi AI

Clone target market: see `00-charter.md`.
Not legal advice. A legal reading without a source is `[inf]` with a question for counsel in `questions.md`.

## Summary

| Barrier | Category | Severity | Market weight | Blocks | Lead time |
|---|---|---|---|---|---|
| BR-001 | GDPR, Stripe & EU trademark | blocks feature | important | F-001, F-010, F-014 | 2–4 weeks |
| BR-002 | University library paywall PDF access | blocks feature | required to sell | F-003, F-007 | 2–4 weeks |
| BR-003 | Chrome Web Store extension review | adds lead time | important | F-003, F-007 | 1–3 weeks |
| BR-004 | Cloud LLM API cost & data privacy | adds cost | required to sell | F-006, F-009, F-011 | 1–2 weeks |
| BR-005 | Interactive PDF highlight coordinate engine | adds lead time | required to sell | F-006, F-009, F-011 | 3–6 weeks |
| BR-006 | University institutional license partnerships | moat | important | F-002, F-004, F-005, F-008, F-012, F-013 | N/A |

### BR-001 GDPR compliance, Stripe recurring billing & Silvi ApS IP
- Category: regulation and licensing / IP
- Blocks: F-001, F-010, F-014
- Gatekeeper: EU GDPR, Stripe, EUIPO (`Silvi®` EU trademark)
- Severity: blocks feature
- Market weight: important
- What it takes: GDPR DPA, 3-month deletion window (`SRC-002`), Stripe PCI compliance, and strict clean-room separation from Silvi ApS IP (§5).
- Mitigation: `slr-engine` runs offline/local-first on Windows (zero cloud PII, zero Stripe billing, zero third-party PDF uploads).
- Evidence: [doc SRC-001], [doc SRC-002]

### BR-002 Paywalled PDF retrieval via institutional library proxies
- Category: permissioned integration / licensing
- Blocks: F-003, F-007
- Gatekeeper: Publisher paywalls & university EZproxy/Shibboleth SSO
- Severity: blocks feature
- Market weight: required to sell
- What it takes: Client-side browser extension leveraging the user's authenticated university library session (`Save to Silvi`).
- Mitigation: `slr-engine` uses Unpaywall/arXiv OA auto-fetch + local manual PDF upload (`SCR-05`).
- Evidence: [doc SRC-004], [doc SRC-014]

### BR-003 Chrome Web Store review & extension permissions
- Category: distribution gatekeepers
- Blocks: F-003, F-007
- Gatekeeper: Google Chrome Web Store review
- Severity: adds lead time
- Market weight: important
- What it takes: Manifest V3 review, host permission justification for PubMed/ERIC/OpenAlex/publisher domains.
- Mitigation: `slr-engine` bypasses browser-extension distribution via direct Python API adapters (`source_adapters.py`) and local file drop.
- Evidence: [doc SRC-004]

### BR-004 Cloud LLM inference cost & manuscript confidentiality
- Category: infrastructure and operating cost
- Blocks: F-006, F-009, F-011
- Gatekeeper: Commercial LLM API providers & unpublished manuscript privacy
- Severity: adds cost
- Market weight: required to sell
- What it takes: Per-paper full-text LLM token cost (explaining €19–€55/mo `Plus` paywall) and contractual non-training guarantees (`SRC-002`).
- Mitigation: `slr-engine` runs local Ollama (`qwen3.5:4b`) at $0 marginal cost with zero external data egress!
- Evidence: [doc SRC-001], [doc SRC-002], [doc SRC-008], [doc SRC-010]

### BR-005 PDF text-coordinate highlight anchoring & jump-to-paragraph UI
- Category: infrastructure and operating cost
- Blocks: F-006, F-009, F-011
- Gatekeeper: PDF.js / PyMuPDF bounding-box rendering inside web UI
- Severity: adds lead time
- Market weight: required to sell
- What it takes: Mapping extracted strings/quotes back to exact PDF page + bbox coordinates for clickable jump-to-highlight verification.
- Mitigation: `slr-engine` already computes verbatim substring verification (`evidence.py`) and `highlights/*.png`; adding clickable page+bbox viewer in `SCR-05`/`SCR-07` closes the UX gap cleanly.
- Evidence: [doc SRC-010], [doc SRC-012]

### BR-006 Danish/European university site-license network moat
- Category: data, content and network effects
- Blocks: F-002, F-004, F-005, F-008, F-012, F-013
- Gatekeeper: University library procurement (DTU, CBS, UC Syd)
- Severity: moat
- Market weight: important
- What it takes: Campus-wide institutional agreements granting students `Plus` access.
- Mitigation: `slr-engine` distributes free local Windows executable/zip (`scripts/package.ps1`) with zero seat fees.
- Evidence: [doc SRC-001]
