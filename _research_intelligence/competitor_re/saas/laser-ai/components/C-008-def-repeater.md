# C-008 Relational DEF Subsection Repeater & Table Mapper
Product name: Data Extraction Form (DEF) · Used in: S-011, S-012 · Status: L4-doc-reconstructed

## Anatomy
| # | Part | Content | Evidence |
|---|---|---|---|
| 1 | Hierarchy Containers | `Tabs -> Sections -> Subsections -> Fields` with dynamic `+ Duplicate subsection` for repeating arms/outcomes/timepoints | [doc SRC-015], [doc SRC-022] |
| 2 | Cooperative Field Group | Linked subfields (e.g., `Outcome name`, `Measure`, `Variance type`, `Value`, `Variance`) + entry-level batch accept/reject | [doc SRC-014], [doc SRC-015] |

## States
| State | Visual change | Evidence |
|---|---|---|
| Entry Batch Review | Shows multiple AI suggestions in one entry with single-click batch accept/reject | [doc SRC-014] |

## Not tested
- Maximum nesting depth and drag-and-drop reordering UX in DEF creator (L4 observe-only).
