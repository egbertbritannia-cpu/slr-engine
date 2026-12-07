# Glossary: EPPI-Reviewer

| Term | Product meaning | Equivalent in `slr-engine` | Source |
|---|---|---|---|
| Non-shareable Review | Single-user review included unlimited with the £10/mo User subscription. | Local single-operator SQLite project DB | `[doc SRC-001]` |
| Shareable Review | Multi-reviewer collaborative review billed separately at £35/mo per review (plus £10/mo per active user). | Multi-reviewer blind crosscheck + `team_import.py` | `[doc SRC-001]` |
| Codeset / Coding Tool | Hierarchical tree of Screening, Standard, Admin, or Quality codes applied to items and full-text PDF spans. | `protocol_versions` criteria + `extraction_schema` + `rubric` | `[doc SRC-003]`, `[doc SRC-004]` |
| Radio-button Code | Mutually exclusive sibling code type (V6.18.1.0) on Include/Exclude/Selectable codes; checking one unchecks siblings under the same parent. | Enum / radio field in `SCR-07` & `SCR-04` Include/Exclude | `[doc SRC-004]` |
| Work Distribution Wizard | Automated assignment wizard splitting uncoded references into reviewer Work Assignments (`Reference Groups`). | `crosscheck.py` deterministic sampling / assignment | `[doc SRC-003]` |
| Priority Screening | Active learning queue reordering unseen records by predicted inclusion probability, paired with statistical Stopping Criteria. | `ai/active_learning.py` `prioritize_v1` (no stopping rule yet) | `[doc SRC-003]` |
| Line-by-line PDF Coding | Highlighting exact PDF text spans and tagging them with hierarchical codes for thematic synthesis and conceptual diagrams. | Verbatim quote extraction (`evidence.py`, plain text only) | `[doc SRC-003]` |
| EPPI-Mapper & EPPI Visualiser | Companion interactive Evidence Gap Map generator (`EPPI-Mapper`) and public web results portal (`EPPI Visualiser`). | `SCR-13` summary tables (no interactive EGM yet) | `[doc SRC-003]`, `[doc SRC-004]`, `[doc SRC-008]` |
