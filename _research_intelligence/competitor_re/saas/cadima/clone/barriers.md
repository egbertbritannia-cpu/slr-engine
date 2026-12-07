# Production barriers: CADIMA

Clone target market: see `00-charter.md`.
Not legal advice. A legal reading without a source is `[inf]` with a question for counsel in `questions.md`.

## Summary

| Barrier | Category | Severity | Market weight | Blocks | Lead time |
|---|---|---|---|---|---|
| BR-001 | Data & format lock-in | adds lead time | important | F-003, F-004, F-009, F-011 | 2–4 weeks |
| BR-002 | Reference format restriction | adds lead time | required to sell | F-004, F-005 | 1–2 weeks |
| BR-003 | Multi-user RBAC & allocation | blocks feature | important | F-002, F-006, F-007, F-010 | 3–6 weeks |
| BR-004 | Screening taxonomy expectations | adds lead time | important | F-007 | 1–2 weeks |
| BR-005 | PDF storage & batch scale | adds cost | required to sell | F-008 | 1–2 weeks |
| BR-006 | Free institutional hosting moat | moat | important | F-012, F-013, F-014 | N/A |

### BR-001 Office `.xlsx` and `.docx` round-trip parsing fidelity
- Category: infrastructure and operating cost
- Blocks: F-003, F-009, F-011
- Gatekeeper: Microsoft Office OpenXML schema compatibility (`openpyxl` / `python-docx`)
- Severity: adds lead time
- Market weight: important (researchers expect Excel offline extraction and Word PRISMA outputs) [inf] Q-008
- What it takes: Strict schema ID locking inside generated `.xlsx` sheets so offline edits re-import cleanly without row/study mismatch, plus `.docx` PRISMA flow diagram generation.
- Mitigation: Use `openpyxl` locked hidden ID columns and `python-docx` / SVG-to-DOCX clean-room templates.
- Evidence: [doc SRC-006], [doc SRC-007]

### BR-002 RIS-only import restriction hurts adoption
- Category: data, content and network effects
- Blocks: F-004, F-005
- Gatekeeper: Bibliographic database export dialects (PubMed, Scopus, WoS, OpenAlex)
- Severity: adds lead time
- Market weight: required to sell (`slr-engine` already supports OpenAlex, CSV, RIS, BibTeX)
- What it takes: Multi-format parser (RIS + BibTeX + CSV + direct API adapters).
- Mitigation: `slr-engine` already clears this via `source_adapters.py`; keep multi-format ingestion.
- Evidence: [doc SRC-002], [doc SRC-006]

### BR-003 Multi-user cloud RBAC & coordinator allocation
- Category: certifications buyers require / architecture
- Blocks: F-002, F-006, F-007, F-010
- Gatekeeper: Institutional IT/GDPR compliance if cloud-hosted
- Severity: blocks feature
- Market weight: important (cloud teams want live co-screening; `slr-engine` uses local-first CSV/JSON exchange)
- What it takes: Authenticated multi-user server, RBAC (`RC` vs `RM`), GDPR privacy policy (`SRC-003`).
- Mitigation: `slr-engine` stays local-first on Windows and bridges team work via `crosscheck.py` & `team_import.py`.
- Evidence: [doc SRC-003], [doc SRC-007]

### BR-004 Custom screening labels beyond binary Include/Exclude
- Category: data, content and network effects
- Blocks: F-007
- Gatekeeper: Reviewer methodology expectations (`Harrison 2020`)
- Severity: adds lead time
- Market weight: important
- What it takes: Support custom tags/categories in addition to Include/Exclude/Unsure.
- Mitigation: Add custom tag support to `slr-engine` screening UI.
- Evidence: [doc SRC-008]

### BR-005 Bulk PDF storage & copyright compliance
- Category: regulation and licensing
- Blocks: F-008
- Gatekeeper: Publisher PDF redistribution restrictions
- Severity: adds cost
- Market weight: required to sell
- What it takes: Private per-project PDF storage (`500` PDFs/batch) without public redistribution of paywalled PDFs.
- Mitigation: `slr-engine` stores PDFs strictly locally under `SLR_ENGINE_DATA/documents/`, avoiding server redistribution liability.
- Evidence: [doc SRC-001], [doc SRC-003]

### BR-006 JKI government-funded free hosting & 1,768-review registry moat
- Category: data, content and network effects
- Blocks: F-012, F-013, F-014
- Gatekeeper: Public institutional funding (JKI / EU FP7 projects)
- Severity: moat
- Market weight: important (zero subscription cost for teams)
- What it takes: Zero-cost public hosting (`cadima.info`) + 1,768 registered public syntheses.
- Mitigation: `slr-engine` competes with zero-cost local-first Windows execution + offline AI (Ollama), requiring zero central server budget.
- Evidence: [doc SRC-004], [doc SRC-006]
