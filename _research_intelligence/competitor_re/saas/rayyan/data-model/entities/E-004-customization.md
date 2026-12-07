# E-004 Customization
Product term: Customization (Decision / Label / Exclusion / Answer) · Parent: E-003 Article · Status: documented-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | PK (inferred) | `[inf] Q-003` |
| article_id | integer | yes | - | FK -> E-003.id | `[doc SRC-005]` |
| user_id | integer | yes | - | reviewer or AI screener id | `[doc SRC-005]` |
| scope | text | no | null | null or `__SYSTEM__STAGE__{sid}__QUESTION__{qid}` | `[doc SRC-005]` |
| key | text | yes | - | `included`, `__EXR__*`, or user label | `[doc SRC-005]` |
| value | text | yes | - | `1`/`0`/`-1` or JSON answer array | `[doc SRC-005]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-003 Article | N:1 | cascade | `[doc SRC-005]` |
| scoped_to | E-005 Stage | N:1 | cascade | `[doc SRC-005]` |

## Lifecycle
Upserted via `POST /customize` or `POST /bulk_customizations`; `-1` removes labels/reasons. `[doc SRC-005]`

## Rules
- `R-005`, `R-006`
