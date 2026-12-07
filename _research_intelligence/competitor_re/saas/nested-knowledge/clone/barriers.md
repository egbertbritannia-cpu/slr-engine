# Production barriers: Nested Knowledge

Clone target market: see `00-charter.md` (local-first Windows academic & SWT302 SLR teams).
Not legal advice. A legal reading without a source is `[inf]` with a question for counsel in `questions.md`.

## Summary

| Barrier | Category | Severity | Market weight | Blocks | Lead time |
|---|---|---|---|---|---|
| BR-001 | Certifications buyers require | adds cost | minor | F-024 | 6-12 months |
| BR-002 | Infrastructure and operating cost | adds cost | important | F-002, F-008, F-009, F-012, F-013, F-015 | 2-6 months |
| BR-003 | Permissioned integrations | blocks feature | minor | F-003, F-023 | 1-3 months |
| BR-004 | Data, content and network effects | moat | minor | F-008 | Ongoing |
| BR-005 | Infrastructure and operating cost | adds cost | minor | F-022 | 3-6 months |
| BR-006 | Intellectual property and terms | blocks feature | required to sell | F-012, F-023 | Ongoing |
| BR-007 | Intellectual property and terms | blocks launch | required to sell | F-001..F-024 | N/A |

### BR-001 Enterprise security policies & vendor approval questionnaires
- Category: certifications buyers require
- Blocks: F-024
- Gatekeeper: Pharma / MedTech enterprise IT vendor-approval teams
- Severity: adds cost
- Market weight: minor (unnecessary for local-first Windows `slr-engine` academic users) [inf] Q-010
- What it takes: Cloud security, penetration testing, incident response SLA, subprocessor disclosures, and Enterprise Plus vendor approval workflows.
- Lead time and cost: 6-12 months [inf] Q-010
- Mitigation: `slr-engine` runs offline on local SQLite WAL with zero cloud SaaS data custody.
- Evidence: [doc SRC-025], [inf] Q-010

### BR-002 OpenAI API inference cost & High-Fidelity multimodal latency
- Category: infrastructure and operating cost
- Blocks: F-002, F-008, F-009, F-012, F-013, F-015
- Gatekeeper: OpenAI API pricing & rate limits
- Severity: adds cost
- Market weight: important
- What it takes: OpenAI LLM calls for Smart Search, Smart Screener (up to 5k abstracts/1k full texts), AST (1-5+ min/study in High Fidelity Mode), SCA, and `ada-002` embeddings for Robot Screener.
- Lead time and cost: High variable API spend (reflected in $695/user/mo Enterprise price) [doc SRC-003], [doc SRC-004], [doc SRC-025]
- Mitigation: `slr-engine` runs local Ollama (`qwen3.5:4b`, `nomic-embed-text`) + scikit-learn TF-IDF/LogReg at `$0` marginal token cost.
- Evidence: [doc SRC-002], [doc SRC-003], [doc SRC-004], [doc SRC-025]

### BR-003 Elsevier Embase API & CCC RightFind commercial partner credentials
- Category: permissioned integrations
- Blocks: F-003, F-023
- Gatekeeper: Elsevier (`apisupport@elsevier.com` manual Institutional Token) & Copyright Clearance Center (CCC RightFind)
- Severity: blocks feature
- Market weight: minor (academic teams export Embase RIS manually or use OpenAlex/PubMed)
- What it takes: Active institutional Embase subscription + commercial API subscription + manually issued Institutional Token tied to API key; separate CCC RightFind license for ISSN rights feeds.
- Lead time and cost: Commercial licenses + manual Elsevier provisioning turnaround [doc SRC-010], [doc SRC-023]
- Mitigation: Support standard Embase/RIS/BibTeX file import (`SCR-03`) and local CSV-editable per-source/journal AI Usage Rights toggles.
- Evidence: [doc SRC-010], [doc SRC-023]

### BR-004 Scite citation classification index dependency in Robot Screener
- Category: data, content and network effects
- Blocks: F-008
- Gatekeeper: Scite.ai commercial citation-statement index (supporting vs contrasting counts)
- Severity: moat
- Market weight: minor (OpenAlex `cited_by_count` + `citation_edges` cover citation graph structure)
- What it takes: Licensed Scite API access for supporting/contrasting citation statement counts per DOI.
- Lead time and cost: Commercial API partnership [doc SRC-002], [doc SRC-011]
- Mitigation: Use OpenAlex citation velocity (`snowball.py`) + local `evidence_graph.py` support/contradict edges.
- Evidence: [doc SRC-002], [doc SRC-011]

### BR-005 Multi-tenant cloud collaboration, white-labeling & Stripe billing
- Category: infrastructure and operating cost
- Blocks: F-022
- Gatekeeper: Cloud SaaS infrastructure & Stripe PCI billing
- Severity: adds cost
- Market weight: minor (`slr-engine` targets local-first single-user + JSON team bundle import)
- What it takes: Real-time multi-org RBAC, seat proration, embeddable public Synthesis hosting, and white-label domains.
- Lead time and cost: 3-6 months [doc SRC-015], [doc SRC-022], [doc SRC-025]
- Mitigation: Explicitly out of scope (`skip` in `features.csv`); `slr-engine` uses `team_import.py` (`SCR-09`) + deterministic `.zip` bundles (`SCR-13`).
- Evidence: [doc SRC-015], [doc SRC-022], [doc SRC-025]

### BR-006 Publisher AI/ML & TDM licensing restrictions per journal ISSN
- Category: intellectual property and terms
- Blocks: F-012, F-023
- Gatekeeper: Journal publishers & CCC RightFind rights records
- Severity: blocks feature
- Market weight: required to sell
- What it takes: Enforcing `Grant` / `Deny` / `Unknown` AI-ML permissions per search engine and per ISSN before running LLM extraction.
- Lead time and cost: Ongoing rights governance; misconfigured enforcement blocks missing-ISSN journals [doc SRC-023]
- Mitigation: Local-only Ollama execution plus clean-room per-source/paper `ai_allowed` flag in `slr-engine`.
- Evidence: [doc SRC-023]

### BR-007 Clean-room IP & Nested Knowledge Terms of Use / GPL RoboPICO boundary
- Category: intellectual property and terms
- Blocks: F-001..F-024
- Gatekeeper: Nested Knowledge Terms of Use (Section 2.2) & GPL license on NK's RobotReviewer fork (`RoboPICO`)
- Severity: blocks launch
- Market weight: required to sell
- What it takes: Never copy Nested Knowledge UI copy, proprietary code, or GPL-licensed `RoboPICO` fork code into proprietary/MIT deliverables.
- Lead time and cost: Ongoing clean-room firewall [doc SRC-011], [doc SRC-026]
- Mitigation: Extract behavioral specs only; build `slr-engine` PICO highlighting cleanly from scratch.
- Evidence: [doc SRC-011], [doc SRC-026]
