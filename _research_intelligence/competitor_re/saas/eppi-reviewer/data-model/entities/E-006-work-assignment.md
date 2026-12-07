# E-006 WorkAssignment
Product term: Work Assignment & Reference Group · Parent: E-001 Review · Status: clean-room-inferred-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | clean-room PK | `[inf] Q-002` |
| review_id | integer | yes | - | FK -> E-001.id | `[doc SRC-003]` |
| assigned_user_id | integer | yes | - | active `£10/mo` reviewer | `[doc SRC-001]` |
| group_name | text | yes | - | Reference Group label | `[doc SRC-003]` |
| item_count | integer | yes | 0 | split by Work Distribution Wizard | `[doc SRC-003]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-001 Review | N:1 | cascade | `[doc SRC-003]` |

## Lifecycle
Generated via Work Distribution Wizard and tracked in Collaborate comparison tables (`[doc SRC-003]`).

## Rules
- `R-008`
