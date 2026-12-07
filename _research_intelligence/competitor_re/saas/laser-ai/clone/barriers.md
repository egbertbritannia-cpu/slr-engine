# Production barriers: Laser AI

Clone target market: see `00-charter.md` (local-first Windows academic & SWT302 SLR teams, with secondary applicability to small HEOR/HTA teams).
Not legal advice. A legal reading without a source is `[inf]` with a question for counsel in `questions.md`.

## Summary

| Barrier | Category | Severity | Market weight | Blocks | Lead time |
|---|---|---|---|---|---|
| BR-001 | Certifications buyers require | adds cost | minor | F-024 | 6-12 months |
| BR-002 | Infrastructure and operating cost | adds cost | important | F-006, F-008, F-012, F-013, F-016, F-017 | 2-6 months |
| BR-003 | Permissioned integrations | blocks feature | minor | F-011 | 1-3 months |
| BR-004 | Regulation and licensing | adds lead time | minor | F-024 | 1-2 months |
| BR-005 | Data, content and network effects | moat | important | F-001, F-002, F-015 | N/A |
| BR-006 | Intellectual property and terms | blocks feature | required to sell | F-013, F-016, F-024 | Ongoing |
| BR-007 | Intellectual property and terms | blocks launch | required to sell | F-001..F-024 | N/A |

### BR-001 Enterprise security attestations (FedRAMP LI-SaaS, SOC 2, ISO 27001)
- Category: certifications buyers require
- Blocks: F-024
- Gatekeeper: Third-party CPA auditors (SOC 2), ISO registrars, FedRAMP 3PAO / JAB
- Severity: adds cost
- Market weight: minor (required for US federal/pharma HTA buyers, unnecessary for local-first Windows `slr-engine` academic users) [inf] Q-010
- What it takes: Annual SOC 2 Type II audit, ISO 27001 ISMS controls, FedRAMP Low-Impact SaaS authorization package.
- Lead time and cost: 6-12 months and $30k-$150k+ annually [inf] Q-010
- Mitigation: `slr-engine` eliminates cloud multi-tenant custody risk via local-first Windows SQLite + loopback Ollama execution (`127.0.0.1:11434`).
- Evidence: [doc SRC-008], [doc SRC-027]

### BR-002 Specialized extraction & table-recognition model inference cost
- Category: infrastructure and operating cost
- Blocks: F-006, F-008, F-012, F-013, F-016, F-017
- Gatekeeper: Cloud GPU / commercial LLM API providers & fine-tuning pipelines
- Severity: adds cost
- Market weight: important (users expect accurate text and table extraction without per-call crashes)
- What it takes: Fine-tuned clinical/animal extraction models, table structure detection (rows/columns/cells), and zero-training enterprise API DPAs.
- Lead time and cost: 2-6 months model evaluation; variable cloud GPU/API cost [doc SRC-005], [doc SRC-006], [doc SRC-030]
- Mitigation: `slr-engine` runs local PyMuPDF table/page extraction + local `qwen3.5:4b` with strict normalized verbatim substring verification (`evidence.py`) at zero marginal token cost.
- Evidence: [doc SRC-005], [doc SRC-006], [doc SRC-009], [doc SRC-030]

### BR-003 Article Galaxy commercial document delivery integration
- Category: permissioned integrations
- Blocks: F-011
- Gatekeeper: Research Solutions (Article Galaxy) commercial subscription & API/account terms
- Severity: blocks feature
- Market weight: minor (academic/SWT302 teams rely on OpenAlex/Unpaywall OA + manual institutional PDF upload)
- What it takes: Commercial Article Galaxy customer account; even in Laser AI, users retrieve PDFs externally via email/browser and manually upload them.
- Lead time and cost: Commercial contract required [doc SRC-008]
- Mitigation: Use OpenAlex/Unpaywall OA discovery (`documents.py`) + manual PDF upload fallback (`SCR-05`), matching Laser AI's own security-isolated manual upload boundary.
- Evidence: [doc SRC-008]

### BR-004 EU GDPR Data Processing Agreement & cross-border SCCs
- Category: regulation and licensing
- Blocks: F-024
- Gatekeeper: EU/UK GDPR regulators & institutional privacy officers
- Severity: adds lead time
- Market weight: minor (for local-first desktop `slr-engine`; required for cloud SaaS)
- What it takes: Published DPA, EU Standard Contractual Clauses (Canada/Poland/US transfers), subprocessor registry, and <18 age gating.
- Lead time and cost: Legal drafting & review (1-2 months) [doc SRC-028], [doc SRC-029]
- Mitigation: Local-first desktop execution keeps all unpublished manuscripts and PDFs strictly on the user's machine.
- Evidence: [doc SRC-028], [doc SRC-029]

### BR-005 Pre-built HEOR/HTA form templates, controlled vocabularies, and GRADEpro ecosystem
- Category: data, content and network effects
- Blocks: F-001, F-002, F-015
- Gatekeeper: Evidence Prime domain curation & McMaster/Cochrane institutional adoption
- Severity: moat
- Market weight: important
- What it takes: Ready-to-use forms for Burden of Disease, Economic Evaluation, Epidemiologic, HSUV, Umbrella, Effectiveness, Medical Devices, Diagnostic reviews, and RoB2.
- Lead time and cost: Domain-expert curation over years [doc SRC-022]
- Mitigation: Ship clean-room JSON templates in `slr-engine` (`SWT302_W7` + standard Cochrane/PICO/RoB2 schema packs) without copying Evidence Prime's proprietary form wording.
- Evidence: [doc SRC-021], [doc SRC-022], [doc SRC-027]

### BR-006 Publisher full-text copyright & TDM/AI license restrictions
- Category: intellectual property and terms
- Blocks: F-013, F-016, F-024
- Gatekeeper: Journal publishers (Elsevier, Springer Nature, Wiley, etc.) and institutional library licenses
- Severity: blocks feature
- Market weight: required to sell (teams cannot legally feed prohibited paywalled PDFs into cloud AI models)
- What it takes: Contractual zero-training guarantees, project-scoped temporary text extraction, and customer license compliance ("prohibits AI processing of any kind" requires manual-only fallback).
- Lead time and cost: Ongoing contractual & per-journal compliance checks [doc SRC-009]
- Mitigation: `slr-engine`'s local-only Ollama (`127.0.0.1:11434`) never transmits full-text PDFs to third-party cloud APIs; add an explicit per-paper/source "AI processing disabled (manual only)" flag.
- Evidence: [doc SRC-009]

### BR-007 Clean-room IP & Evidence Prime Terms of Service boundary
- Category: intellectual property and terms
- Blocks: F-001..F-024
- Gatekeeper: Evidence Prime Inc. Terms of Service & Trademarks
- Severity: blocks launch
- Market weight: required to sell
- What it takes: Never copy Laser AI/Evidence Prime UI copy, trademarks (`SuperDeduper`, `Laser AI`), code, or proprietary prompt text; rebuild behaviors clean-room.
- Lead time and cost: Engineering discipline (ongoing) [doc SRC-029], [inf] Q-008
- Mitigation: Clean-room behavioral specification only; `slr-engine` uses Classic Mac System 7 UI and original prompts/schemas.
- Evidence: [doc SRC-029], [inf] Q-008
