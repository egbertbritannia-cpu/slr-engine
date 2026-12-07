# E-005 Stage
Product term: Stage & Extraction Question · Parent: E-001 Review · Status: documented-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | PK (`stages/{id}`) | `[doc SRC-005]` |
| review_id | integer | yes | - | FK -> E-001.id | `[doc SRC-005]` |
| name | text | yes | - | display label | `[doc SRC-005]` |
| phase | text | yes | - | e.g. `screening`, `extraction` | `[doc SRC-005]` |
| type | text | yes | - | e.g. `included`, `maybe` | `[doc SRC-005]` |
| questions_json | json | no | `[]` | child `/questions` items | `[doc SRC-005]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-001 Review | N:1 | cascade | `[doc SRC-005]` |
| scopes | E-004 Customization | 1:N | cascade | `[doc SRC-005]` |

## Lifecycle
Created via `POST /stages`, populated via `POST /stages/{id}/import`, extended via `/questions`. `[doc SRC-005]`

## Rules
- `R-006`
