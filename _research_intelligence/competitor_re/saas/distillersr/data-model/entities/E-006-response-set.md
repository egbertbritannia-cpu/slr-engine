# E-006 ResponseSet
Product term: Form Response Set · Parent: E-004 Reference · Status: documented-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | PK (`response_set_id`) | `[doc SRC-005]` |
| refid | integer | yes | - | FK -> E-004.refid | `[doc SRC-005]` |
| form_id | integer | yes | - | FK -> E-003.form_id | `[doc SRC-005]` |
| user_id | integer | yes | - | reviewer or DAISY bot id | `[doc SRC-005]` |
| submitted_at | datetime | no | null | ISO timestamp for audit trail | `[doc SRC-005]` |
| is_draft | boolean | yes | false | draft vs committed | `[doc SRC-005]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-004 Reference | N:1 | cascade | `[doc SRC-005]` |
| belongs_to | E-003 LevelForm | N:1 | cascade | `[doc SRC-005]` |

## Lifecycle
Templated via `GET /response-set-template`; queried via `POST /form-status` (`[doc SRC-005]`).

## Rules
- `R-002`, `R-003`, `R-009`
