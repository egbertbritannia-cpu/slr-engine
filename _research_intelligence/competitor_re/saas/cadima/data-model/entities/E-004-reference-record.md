# E-004 ReferenceRecord
Product term: Article / Report · Parent: E-002 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK | [doc SRC-006] |
| synthesis_id | integer | yes | - | FK -> E-002 | [doc SRC-002] |
| search_batch_id | integer | yes | - | FK -> E-003 | [doc SRC-002] |
| title | text | yes | - | Parsed from RIS | [doc SRC-006] |
| abstract | text | no | null | Missing abstract highlighted in UI | [doc SRC-006] |
| doi | string | no | null | Used in dedup [inf] Q-003 | [inf] Q-003 |
| pdf_path | string | no | null | Bulk uploaded full-text PDF | [doc SRC-001], [doc SRC-008] |
| dedup_status | enum | yes | unique | `unique` \| `potential_duplicate` \| `removed_duplicate` | [doc SRC-002], [doc SRC-006] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| has_ratings | E-005 | 1:N | cascade | Screening votes | [doc SRC-006] |
| splits_into | E-006 | 1:N | restrict | `Select studies from papers` | [doc SRC-002], [doc SRC-006] |

## Lifecycle
Created and transitioned sequentially along the coordinator-gated review stages (`[doc SRC-006]`, `[doc SRC-007]`).

## Not tested
- Exact MySQL column types, nullable constraints, and cascade rules (`Q-002`, `Q-007`, `Q-011`).
