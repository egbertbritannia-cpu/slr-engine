# E-004 QualityQuestion
Product term: QA Checklist Question · Parent: E-002 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK | [doc SRC-005] |
| review_id | integer | yes | - | FK -> E-002 | [doc SRC-005] |
| description | text | yes | - | Question text | [doc SRC-005] |
| sort_order | integer | yes | 0 | Reorderable (`blog/11`) | [doc SRC-007] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| answered_by | E-006 | 1:N | cascade | Study QA answers | [doc SRC-005] |

## Lifecycle
Created in Planning (`E-002`, `E-004`, `E-005`) and populated in Conducting (`E-003`, `E-006`, `E-007`) (`[doc SRC-002]`, `[doc SRC-007]`).

## Not tested
- Exact Django column types and foreign-key constraints in production Postgres/DB (`Q-002`, `Q-006`).
