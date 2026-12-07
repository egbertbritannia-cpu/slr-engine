# E-003 SearchStringBatch
Product term: Search String · Parent: E-002 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK | [doc SRC-002] |
| synthesis_id | integer | yes | - | FK -> E-002 | [doc SRC-002] |
| source_name | string | yes | - | Search engine / database name | [doc SRC-006], [doc SRC-007] |
| search_string | text | yes | - | Query string applied | [doc SRC-007] |
| ris_filename | string | no | null | Uploaded RIS `.txt` file | [doc SRC-002] |
| is_selected | boolean | yes | false | `select` checkbox gating merged pool | [doc SRC-002] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-002 | N:1 | cascade | Parent synthesis | [doc SRC-002] |
| yields | E-004 | 1:N | cascade | Imported records [inf] Q-003 | [inf] Q-003 |

## Lifecycle
Created and transitioned sequentially along the coordinator-gated review stages (`[doc SRC-006]`, `[doc SRC-007]`).

## Not tested
- Exact MySQL column types, nullable constraints, and cascade rules (`Q-002`, `Q-007`, `Q-011`).
