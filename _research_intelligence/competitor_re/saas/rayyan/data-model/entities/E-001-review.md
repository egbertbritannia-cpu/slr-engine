# E-001 Review
Product term: Review · Parent: none · Status: documented-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | PK (`reviews/{id}`) | `[doc SRC-005]` |
| title | text | yes | - | non-empty | `[doc SRC-005]` |
| description | text | no | null | review summary | `[doc SRC-005]` |
| is_blind | boolean | yes | false | toggled via `/blind` | `[doc SRC-005]` |
| archived | boolean | yes | false | `409` on live ops if true | `[doc SRC-005]` |
| plan_tier | enum | yes | free | free \| essential \| advanced \| business \| enterprise | `[doc SRC-001]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| has_many | E-002 Search | 1:N | cascade | `[doc SRC-005]` |
| has_many | E-003 Article | 1:N | cascade | `[doc SRC-005]` |
| has_many | E-005 Stage | 1:N | cascade | `[doc SRC-005]` |
| has_many | E-007 Criterion | 1:N | cascade | `[doc SRC-005]` |

## Lifecycle
Created via `POST /api/v1/reviews` or copied via `/copy`; archived/unarchived via `/archive` and `/unarchive`. `[doc SRC-005]`

## Rules
- `R-001`, `R-003`, `R-004`
