# E-003 LevelForm
Product term: Level-Form (`LevelFormSettings`) · Parent: E-002 Level · Status: documented-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| form_id | integer | yes | - | PK (`forms/{formId}`) | `[doc SRC-005]` |
| level_id | integer | yes | - | FK -> E-002.id | `[doc SRC-005]` |
| parent_form_id | integer | no | null | self-FK for nested forms | `[doc SRC-005]` |
| is_repeatable | boolean | yes | false | allow multiple form instances | `[doc SRC-005]` |
| display_order | integer | yes | 0 | ordering within level | `[doc SRC-005]` |
| allow_clone | boolean | yes | false | clone prior answers | `[doc SRC-005]` |
| auto_submit | boolean | yes | false | auto-submit rules | `[doc SRC-005]` |
| daisy_submit_response | boolean | yes | false | autonomous DAISY form fill | `[doc SRC-005]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-002 Level | N:1 | cascade | `[doc SRC-005]` |
| has_many | E-005 Question | 1:N | cascade | `[doc SRC-005]` |
| has_many | E-006 ResponseSet | 1:N | cascade | `[doc SRC-005]` |

## Lifecycle
Created via `POST /projects/{id}/forms`, configured per Level in `LevelFormSettings`, queried via `GET /levels/{lid}/forms/{fid}` (`[doc SRC-005]`).

## Rules
- `R-002`, `R-005`, `R-010`
