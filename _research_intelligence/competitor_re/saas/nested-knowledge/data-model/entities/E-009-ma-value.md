# E-009 Intervention, Data Element & MA Value
Product term: Intervention / Data Element (Yellow) · Parent: E-008 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| study_id | uuid | yes | - | FK to E-006 | [doc SRC-005] |
| intervention_tag_id | uuid | yes | - | FK to E-008 (`node_kind = intervention`) | [doc SRC-017] |
| data_element_id | uuid | yes | - | FK to E-008 (`node_kind = data_element`) | [doc SRC-017] |
| variable_type | enum | yes | - | `continuous \| dichotomous \| categorical` | [doc SRC-017], [doc SRC-027] |
| element_role | enum | yes | `outcome` | `baseline \| outcome` | [doc SRC-017] |
| value_payload | jsonb | yes | `{}` | `{n, N, pct, mean, median, sd, iqr, ci95}` | [doc SRC-017] |
| source_table_ref | text | no | null | Linked source table reference for SMAE traceability | [doc SRC-005] |
| mode | enum | yes | `single` | `single \| dual \| smae` | [doc SRC-005], [doc SRC-027] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to_study | E-006 | N:1 | cascade | [doc SRC-005] |
| references_tag | E-008 | N:1 | restrict | [doc SRC-017] |

## Lifecycle
Configured as Interventions + Data Elements -> Populated manually or via SMAE (`<30` studies, tables-only) -> Aggregated in Random/Fixed Summary & NMA [doc SRC-005], [doc SRC-017], [doc SRC-018].

## Rules
- R-018, R-023

## Not tested
- Exact timepoint schema for longitudinal outcomes (L4 observe-only).
