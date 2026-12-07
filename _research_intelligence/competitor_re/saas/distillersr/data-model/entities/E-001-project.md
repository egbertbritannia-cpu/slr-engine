# E-001 Project
Product term: Project · Parent: none · Status: documented-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | PK (`projects/{id}`) | `[doc SRC-005]` |
| name | text | yes | - | non-empty project title | `[doc SRC-005]` |
| curator_repositories | json | no | `[]` | linked CuratorCR repos | `[doc SRC-005]` |
| plan_tier | enum | yes | student | student \| faculty \| research \| departmental \| institutional \| corporate | `[doc SRC-001]`, `[doc SRC-002]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| has_many | E-002 Level | 1:N | cascade | `[doc SRC-005]` |
| has_many | E-004 Reference | 1:N | cascade | `[doc SRC-005]` |
| has_many | E-007 DataramaReport | 1:N | cascade | `[doc SRC-005]` |

## Lifecycle
Listed via `GET /projects`, inspected via `GET /projects/{id}`; projects on lapsed subscriptions >60 days lose upgrade compatibility guarantees (`[doc SRC-004]`, `[doc SRC-005]`).

## Rules
- `R-001`, `R-006`
