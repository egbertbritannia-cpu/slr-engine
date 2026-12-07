# E-010 Controlled Vocabulary & Term
Product term: Controlled Vocabulary · Parent: E-001 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| organization_id | uuid | yes | - | FK to E-001 | [doc SRC-021] |
| name | text | yes | - | Dictionary name | [doc SRC-021] |
| terms_tree | jsonb | yes | `[]` | Hierarchical `Parent -> Child -> Sibling` concepts | [doc SRC-021] |
| suggested_terms | jsonb | no | `[]` | Terms mined from prior org project extractions | [doc SRC-021] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| owned_by_org | E-001 | N:1 | cascade | [doc SRC-021] |

## Lifecycle
Created/edited by Owner/Admin/Data Manager -> Imported into project DEF by Project Manager -> Exportable [doc SRC-021].

## Rules
- R-019

## Not tested
- Exact export file format (CSV vs JSON vs SKOS) (L4 observe-only).
