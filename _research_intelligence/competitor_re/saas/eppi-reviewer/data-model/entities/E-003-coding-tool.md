# E-003 CodingTool
Product term: Coding Tool / Codeset · Parent: E-001 Review · Status: clean-room-inferred-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | clean-room PK | `[inf] Q-001` |
| review_id | integer | yes | - | FK -> E-001.id | `[doc SRC-003]` |
| name | text | yes | - | codeset title | `[doc SRC-003]` |
| tool_category | enum | yes | standard | screening \| standard \| admin \| outcome | `[doc SRC-003]`, `[doc SRC-004]` |
| entry_mode | enum | yes | single | single \| double_comparison | `[doc SRC-003]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-001 Review | N:1 | cascade | `[doc SRC-003]` |
| has_many | E-004 CodeNode | 1:N | cascade | `[doc SRC-004]` |

## Lifecycle
Created manually or via Importing Standard Codesets; `Admin` category forbids radio-button codes (`[doc SRC-003]`, `[doc SRC-004]`).

## Rules
- `R-006`
