# E-005 Question & AnswerOption
Product term: Form Question · Parent: E-003 LevelForm · Status: documented-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| question_id | integer | yes | - | PK (`questions/{questionid}`) | `[doc SRC-005]` |
| form_id | integer | yes | - | FK -> E-003.form_id | `[doc SRC-005]` |
| question_text | text | yes | - | prompt / field label | `[doc SRC-005]` |
| question_type | text | yes | - | radio, checkbox, text, numeric, etc. | `[doc SRC-005]` |
| mandatory | boolean | yes | false | blocks final submit if empty | `[doc SRC-005]` |
| available_answers | json | no | `[]` | `id`, `text`, `inclusion_status` | `[doc SRC-005]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-003 LevelForm | N:1 | cascade | `[doc SRC-005]` |

## Lifecycle
Managed via `/forms/{formid}/questions` and `/questions/{qid}/answers` (`[doc SRC-005]`).

## Rules
- `R-002`, `R-005`
