# E-005 ItemCoding
Product term: Item Coding / PDF Highlight / Outcome Value · Parent: E-002 ReferenceItem · Status: clean-room-inferred-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | clean-room PK | `[inf] Q-001` |
| item_id | integer | yes | - | FK -> E-002.id | `[doc SRC-003]` |
| code_id | integer | yes | - | FK -> E-004.id | `[doc SRC-004]` |
| coder_id | integer | yes | - | user or LLM agent id | `[doc SRC-003]`, `[doc SRC-005]` |
| pdf_excerpt | text | no | null | line-by-line PDF highlight text | `[doc SRC-003]` |
| numeric_value | float | no | null | numerical / outcome entry | `[doc SRC-003]` |
| is_completed | boolean | yes | true | completed vs reconciliation pending | `[doc SRC-003]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-002 ReferenceItem | N:1 | cascade | `[doc SRC-003]` |
| belongs_to | E-004 CodeNode | N:1 | cascade | `[doc SRC-004]` |

## Lifecycle
Committed quasi-real-time per click (`[doc SRC-002]`); sibling radio ticks uncheck prior sibling assignments (`[doc SRC-004]`).

## Rules
- `R-004`, `R-009`
