# Implications for the clone

## Copy
| Area | Item | Why | Refs |
|---|---|---|---|
| Extraction | Studification (`Merge as study` / `Un-merge`) | Prevents double-counting multi-paper trials in extraction & synthesis | F-010, R-009 |
| Extraction | Live template updates & quote-backed AI characteristic suggestions | Reduces schema lock-in while preserving verbatim provenance | F-011, F-012, R-011 |
| Screening | PICOS/PECOS/PCC keyword highlight suggestions (green/red) | Speeds manual T&A scanning without black-box automation | F-007 |
| Export | Real-time visual PRISMA 2020 flow diagram | Most-praised Covidence feature across Reddit & PMC6958795 | F-014 |

## Avoid
| Area | Item | Why | Refs |
|---|---|---|---|
| Pricing/Data | 500-record trial cap & 7-day deletion; `$339/yr` single-review paywall | Top user frustration (`B-001`); drives unfunded researchers to R/spreadsheets | B-001, R-001, R-013 |
| Extraction | Blocking deletion of custom fields (`Extraction 1`) & breaking RevMan export (`Extraction 2`) | Causes template regret and export traps | B-004, R-012 |
| Audit | Blocking CSV export of voting & conflict history | Peer reviewers demand full conflict audit trails (`slr-engine` already exports JSON) | B-005, R-005 |

## Improve
| Area | Item | How | Refs |
|---|---|---|---|
| Screening UX | Native keyboard hotkeys (`I`/`E`/`U`) in `SCR-04` | Eliminates need for third-party Tampermonkey scripts | B-002 |
| Governance | Immutable SHA-256 protocol & append-only decision history | Prevents accidental mid-review partner data resets | B-003 |
| Privacy | 100% local-first SQLite + Ollama execution | Eliminates ToS non-commercial ML data license & cloud upload risk | `SRC-002`, `fixes.md` |
