# Production barriers: Parsifal (Web Flow)

Clone target market: see `00-charter.md`.
Not legal advice. A legal reading without a source is `[inf]` with a question for counsel in `questions.md`.

## Summary

| Barrier | Category | Severity | Market weight | Blocks | Lead time |
|---|---|---|---|---|---|
| BR-001 | Operational hosting & GDPR | blocks feature | important | F-001, F-012, F-013 | 2–4 weeks |
| BR-002 | Publisher search API keys | blocks feature | minor | F-006, F-007 | 2–6 weeks |
| BR-003 | Dual-blind screening expectations | adds lead time | required to sell | F-008 | 2–3 weeks |
| BR-004 | Typed form integrity & migration safety | adds lead time | required to sell | F-004, F-005, F-009, F-010 | 1–2 weeks |
| BR-005 | PICOC taxonomy expectations | adds lead time | important | F-002, F-003 | 1 week |
| BR-006 | Export completeness (.docx/BibTeX/PRISMA) | adds lead time | required to sell | F-011 | 1–2 weeks |

### BR-001 Hosted SaaS reliability, GDPR account deletion & ownership transfer
- Category: certifications buyers require / infrastructure
- Blocks: F-001, F-012, F-013
- Gatekeeper: GDPR Right-to-Erasure (`#131`), uptime SLA (`HTTP 500` outages `#163`–`#165`)
- Severity: blocks feature
- Market weight: important
- What it takes: Reliable hosting, account deletion (`#131`), username updates (`#126`), privacy/ToS disclosures (`Q-001`).
- Mitigation: `slr-engine` runs local-first on Windows (zero central server SPOF or login outage risk).
- Evidence: [doc SRC-009], [inf] Q-001

### BR-002 Elsevier Scopus / ScienceDirect API integration maintenance
- Category: permissioned integration
- Blocks: F-006, F-007
- Gatekeeper: Elsevier Developer Portal API keys & institutional entitlements
- Severity: blocks feature
- Market weight: minor (users fall back to BibTeX upload/paste)
- What it takes: Valid Elsevier API keys and ongoing schema maintenance (broken on hosted `parsif.al` `#54`, `#149`).
- Mitigation: `slr-engine` prioritizes open scholarly APIs (OpenAlex, Semantic Scholar) + BibTeX/RIS import (`source_adapters.py`).
- Evidence: [doc SRC-007], [doc SRC-009], [doc SRC-010]

### BR-003 Multi-reviewer blind screening & conflict adjudication
- Category: data, content and network effects
- Blocks: F-008
- Gatekeeper: Systematic review methodological standards (PRISMA / Cochrane / SWT302)
- Severity: adds lead time
- Market weight: required to sell
- What it takes: Independent per-reviewer vote records + conflict detection instead of Parsifal's single shared status (`#95`).
- Mitigation: `slr-engine` already enforces blind 20% cross-check + `conflicts` adjudication (`SCR-08`).
- Evidence: [doc SRC-010], [doc SRC-011]

### BR-004 Relational schema integrity across QA & Extraction edits
- Category: infrastructure and operating cost
- Blocks: F-004, F-005, F-009, F-010
- Gatekeeper: Safe schema migrations & unique constraints (`article_id, field_id`)
- Severity: adds lead time
- Market weight: required to sell
- What it takes: Strict `UNIQUE` constraint preventing `#162` duplicate extraction crashes and isolated FKs preventing `#133` cascade wipes.
- Mitigation: Enforce `UNIQUE` keys and immutable `protocol_versions` in `slr-engine` `schema.py`.
- Evidence: [doc SRC-009]

### BR-005 PICOC Context mapping & keyword synonym ordering
- Category: data, content and network effects
- Blocks: F-002, F-003
- Gatekeeper: Software Engineering SLR guidelines (Kitchenham & Charters / Wohlin)
- Severity: adds lead time
- Market weight: important
- What it takes: Dedicated `Context` field alongside PICO + synonym grouping + non-destructive suggested query preview.
- Mitigation: Extend `slr-engine` `protocol.py` optionally for PICOC `Context`.
- Evidence: [doc SRC-004], [doc SRC-008], [doc SRC-009]

### BR-006 Filtered BibTeX / `.docx` / PRISMA export expectations
- Category: data, content and network effects
- Blocks: F-011
- Gatekeeper: Academic manuscript & LaTeX workflows
- Severity: adds lead time
- Market weight: required to sell
- What it takes: Filtered export (`Accepted` only `#97`), `.bib` export (`#98`), clean ISO dates in Excel (`#128`), and PRISMA diagram.
- Mitigation: Add `.bib` filtered export & ISO date formatting to `slr-engine` `exporting.py`.
- Evidence: [doc SRC-007], [doc SRC-009], [doc SRC-010]
