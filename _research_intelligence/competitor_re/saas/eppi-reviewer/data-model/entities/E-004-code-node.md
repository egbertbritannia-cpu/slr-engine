# E-004 CodeNode
Product term: Code & Radio-Button Code · Parent: E-003 CodingTool · Status: clean-room-inferred-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | clean-room PK | `[inf] Q-001` |
| tool_id | integer | yes | - | FK -> E-003.id | `[doc SRC-004]` |
| parent_code_id | integer | no | null | self-FK (locked if is_radio) | `[doc SRC-004]` |
| label | text | yes | - | codename | `[doc SRC-004]` |
| code_type | enum | yes | selectable | include \| exclude \| selectable \| admin \| outcome | `[doc SRC-003]`, `[doc SRC-004]` |
| is_radio | boolean | yes | false | mutual exclusivity among siblings | `[doc SRC-004]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-003 CodingTool | N:1 | cascade | `[doc SRC-004]` |
| has_many | E-005 ItemCoding | 1:N | cascade | `[doc SRC-004]` |

## Lifecycle
Created in Edit Coding Tools / Item Details / Collaborate; radio->non-radio allowed, reverse & parent move blocked (`[doc SRC-004]`).

## Rules
- `R-004`, `R-005`, `R-006`
