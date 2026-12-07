# E-007 Criterion & AI Screener Run
Product term: Criterion / AiScreener · Parent: E-001 Review · Status: documented-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | PK (`criteria/{id}`) | `[doc SRC-005]` |
| review_id | integer | yes | - | FK -> E-001.id | `[doc SRC-005]` |
| criterion_payload | json | yes | `{}` | PICO / inclusion / exclusion spec | `[doc SRC-005]` |
| ai_model_name | text | no | null | e.g. `gpt-4.1-mini` | `[doc SRC-005]` |
| screener_status | enum | no | pending | pending \| in_progress \| finished | `[doc SRC-003]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-001 Review | N:1 | cascade | `[doc SRC-005]` |

## Lifecycle
Managed via `/criteria` CRUD endpoints and consumed by `POST /ai_screeners`. `[doc SRC-005]`

## Rules
- `R-009`, `R-010`
