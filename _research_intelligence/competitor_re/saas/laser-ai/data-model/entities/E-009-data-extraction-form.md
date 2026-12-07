# E-009 Data Extraction Form (DEF) & Version
Product term: Data Extraction Form · Parent: E-003 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| project_id | uuid | yes | - | FK to E-003 | [doc SRC-015] |
| version | integer | yes | 1 | Versioned on ongoing-stage modifications | [doc SRC-014] |
| status | enum | yes | `draft` | `draft \| active \| archived` | [doc SRC-014] |
| schema_tree | jsonb | yes | `{}` | Relational hierarchy: `Tabs -> Sections -> Subsections (repeatable) -> Fields` | [doc SRC-015], [doc SRC-022] |
| field_ai_bindings | jsonb | no | `{}` | Maps field IDs to specialized human/animal AI models | [doc SRC-005] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to_project | E-003 | N:1 | cascade | [doc SRC-015] |
| binds_vocabularies | E-010 | M:N | restrict | [doc SRC-021] |

## Lifecycle
Loaded from org template or built -> Saved as draft -> Published -> Versioned (preserving group-level links) [doc SRC-014], [doc SRC-022].

## Rules
- R-018

## Not tested
- Exact JSON representation of `autoconnect` / `many` links (`Q-009`) (L4 observe-only).
