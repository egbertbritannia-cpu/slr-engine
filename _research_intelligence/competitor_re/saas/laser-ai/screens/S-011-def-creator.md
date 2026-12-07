# S-011 Data Extraction Form (DEF) Creator
Features: F-014, F-015, F-019 · URL: `/projects/:id/extraction/form` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Authors relational Data Extraction Forms organized into `Tabs -> Sections -> Subsections -> Fields` with repeating groups (arms, outcomes, timepoints), assigns specialized AI extraction models per field, binds Controlled Vocabularies (`C-006`), manages draft/published form versions, and supports previewing earlier versions [doc SRC-005], [doc SRC-014], [doc SRC-015], [doc SRC-022].

## Entry points
- Data Extraction stage dashboard setup or `New form` / `Load template` (`S-003`).

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | General Settings & Versioning | Form name, draft save, version selector & earlier-version preview | - | [doc SRC-014] |
| 2 | Relational Tree Builder | `Tabs -> Sections -> Subsections -> Fields`, repeating group flags, entity connectors | C-008 | [doc SRC-015], [doc SRC-022] |
| 3 | Field & AI Model Inspector | Field type (text, vocabulary, numeric/unit), assigned AI model (e.g. `Study design - Universal`), template picker | - | [doc SRC-005], [doc SRC-022] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Draft | Clicking `Save draft` | Editable form not yet published to extractors | [doc SRC-014] |
| Ongoing / Versioned | Editing DEF after extraction started | Preserves group-level links to outcome names and study arms (`v1.9.0` fix) | [doc SRC-014] |

## Rules
- R-018, R-019 [doc SRC-014], [doc SRC-015], [doc SRC-021], [doc SRC-022].

## Not tested
- Exact JSON/DB representation of entity connectors (`autoconnect` / `many` in `SRC-018`) (`Q-009`).
