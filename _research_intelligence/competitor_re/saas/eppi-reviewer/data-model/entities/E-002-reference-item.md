# E-002 ReferenceItem
Product term: Reference Item & Duplicate Group · Parent: E-001 Review · Status: clean-room-inferred-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | clean-room PK | `[inf] Q-002` |
| review_id | integer | yes | - | FK -> E-001.id | `[doc SRC-003]` |
| title | text | yes | - | reference title | `[doc SRC-003]` |
| abstract | text | no | null | abstract text | `[doc SRC-003]` |
| source_name | text | no | null | RIS / Zotero / OpenAlex | `[doc SRC-003]`, `[doc SRC-005]` |
| duplicate_group_id | integer | no | null | auto or manual duplicate cluster | `[doc SRC-003]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-001 Review | N:1 | cascade | `[doc SRC-003]` |
| has_many | E-005 ItemCoding | 1:N | cascade | `[doc SRC-003]` |

## Lifecycle
Imported via RIS, Zotero, or OpenAlex; grouped via Deduplication (`[doc SRC-003]`, `[doc SRC-006]`).

## Rules
- `R-007`
