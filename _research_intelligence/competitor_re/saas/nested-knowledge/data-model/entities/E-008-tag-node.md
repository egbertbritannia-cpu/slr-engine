# E-008 Tag Node & Tag Application
Product term: Tag / Smart Tag · Parent: E-003 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| nest_id | uuid | yes | - | FK to E-003 | [doc SRC-024] |
| parent_tag_id | uuid | no | null | Self-FK forming Tag Hierarchy | [doc SRC-024] |
| name | text | yes | - | Tag / question label | [doc SRC-024] |
| node_kind | enum | yes | `standard` | `standard \| intervention \| data_element` | [doc SRC-027] |
| question_type | enum | no | null | `single_apply \| single_select \| multiple_select` | [doc SRC-027] |
| hidden_in_synthesis | boolean | yes | false | Hides node in S-013 while keeping AutoLit data | [doc SRC-016] |
| provenance_source | enum | yes | `human` | `human \| core_smart_tag \| adaptive_smart_tag` | [doc SRC-004], [doc SRC-024] |
| annotation_span | jsonb | no | null | In-text / High Fidelity table/figure annotation | [doc SRC-004] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to_nest | E-003 | N:1 | cascade | [doc SRC-024] |
| applied_to_study | E-006 | M:N | cascade | [doc SRC-004] |

## Lifecycle
Configured in `S-009` -> AI recommended or auto-applied (`Recommend` vs `Apply`) -> Live rendered in Sunburst/Dendrogram (`S-013`) [doc SRC-004], [doc SRC-016].

## Rules
- R-015, R-016, R-017, R-022

## Not tested
- Exact JSON representation of `annotation_span` on tables/diagrams (L4 observe-only).
