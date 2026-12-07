# Findings

## Problems

| ID | Finding | Severity | Where | Evidence |
|---|---|---|---|---|
| B-001 | RIS-only ingestion lock-in: Reference import only accepts `.ris` or `.txt` (containing RIS data) files; no native BibTeX, CSV, or direct PubMed/OpenAlex search ingestion inside the reference importer. | medium | Import References | [doc SRC-016] |
| B-002 | Irreversible batch/automation choices: Enabling automated task distribution cannot be undone once turned on, and reference batches cannot be removed once distributed. | medium | Task Distribution / Import | [doc SRC-016], [doc SRC-020] |
| B-003 | Sent screening decisions locked to researchers: Once a reviewer clicks `Send decision`, they cannot edit their own decisions — only Manager mode can modify them in References panel. | low | TiAb Focus Mode / Reference List | [doc SRC-019] |
| B-004 | Manual PDF retrieval boundary: OpenAlex and Article Galaxy links open externally; users must download PDFs outside Laser AI and re-upload manually (due to FedRAMP/SOC2/ISO27001 isolation). | medium | Full-Text Retrieval | [doc SRC-008] |
| B-005 | Strict auto-matching constraints: Automatic PDF-to-reference matching requires strict `AuthorName-Year-Title.pdf` filename syntax, caps PDFs at 60 pages, and fails on image-only PDFs. | medium | PDF Matching | [doc SRC-025] |
| B-006 | High entry price floor ($3,000/project or $3,000/user/year) with no free self-serve tier beyond demo test projects, pricing out individual students and unfunded academic teams. | high | Pricing | [doc SRC-027] |
| B-007 | Sparse public SaaS review footprint (Capterra/G2 gated behind Cloudflare; validation primarily via vendor/ISPOR abstracts and OSF protocols). | low | Market Transparency | [doc SRC-027], [doc SRC-030], [doc SRC-031] |

## Strengths

- **SuperDeduper 4-tier confidence banding** (`Very High >= 0.9`, `High >= 0.7`, `Medium >= 0.4`, `Low and Mixed >= 0.01`) with lowest-pairwise cluster classification achieved 99.4% accuracy, 98.2% sensitivity, >99.9% specificity, and 0 false positives in the top 3 tiers across 40,000+ records [doc SRC-001], [doc SRC-002].
- **Modular promptless Screening Decision Logic**: Decomposes narrative protocol criteria into ordered Yes/No/Unclear logic trees with rationale and highlighted text, eliminating user prompt engineering [doc SRC-003], [doc SRC-004].
- **Database-first relational DEF (`Tabs -> Sections -> Subsections -> Fields`)**: Avoids wide sparse spreadsheets by dynamically repeating arm/outcome/timepoint subsections and supporting cooperative multi-field extraction models + table cell extraction [doc SRC-006], [doc SRC-015], [doc SRC-022].
- **Verbatim PDF provenance & calibration telemetry**: Every AI extraction suggestion links directly to an underlined/flashing PDF passage, and the dashboard tracks field-level *AI suggestion acceptance rates* for pilot calibration [doc SRC-005], [doc SRC-013], [doc SRC-014].
- **Enterprise compliance & zero-training separation**: FedRAMP LI-SaaS, SOC 2, ISO 27001, EU GDPR DPA with SCCs, and explicit contractual prohibition on LLM training over customer full-text PDFs [doc SRC-008], [doc SRC-009], [doc SRC-028].
