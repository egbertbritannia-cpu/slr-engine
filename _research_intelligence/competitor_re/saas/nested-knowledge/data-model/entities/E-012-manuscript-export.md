# E-012 Manuscript & Custom Export
Product term: Manuscript / Abstract / Custom Table Export · Parent: E-003 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| nest_id | uuid | yes | - | FK to E-003 | [doc SRC-027] |
| artifact_kind | enum | yes | - | `manuscript \| abstract \| smart_abstract \| smart_insights \| custom_table` | [doc SRC-001], [doc SRC-027] |
| content_payload | jsonb | yes | `{}` | Draft text / column layout / live Synthesis embed links | [doc SRC-027] |
| export_format | enum | yes | `csv` | `csv \| ris \| pdf \| png \| tiff \| jpeg` | [doc SRC-012], [doc SRC-027] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to_nest | E-003 | N:1 | cascade | [doc SRC-027] |

## Lifecycle
Authored or configured in `S-014` -> Dynamically references Synthesis tables/figures -> Exported [doc SRC-027].

## Rules
- R-024, R-025

## Not tested
- Exact DOCX/LaTeX export options in Manuscript Editor (L4 observe-only).
