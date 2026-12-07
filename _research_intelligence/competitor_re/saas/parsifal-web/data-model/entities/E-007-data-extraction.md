# E-007 DataExtraction
Product term: Extracted Value · Parent: E-003 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK | [doc SRC-006] |
| article_id | integer | yes | - | FK -> E-003 | [doc SRC-006] |
| field_id | integer | yes | - | FK -> E-005 (lacks uniqueness `#162`) | [doc SRC-009] |
| value | text | no | null | Type-validated value | [doc SRC-006] |
| is_done | boolean | yes | false | Completion flag (`#129`, `#130`) | [doc SRC-009] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| extracts_for | E-003 | N:1 | cascade | Target article | [doc SRC-006] |

## Lifecycle
Created in Planning (`E-002`, `E-004`, `E-005`) and populated in Conducting (`E-003`, `E-006`, `E-007`) (`[doc SRC-002]`, `[doc SRC-007]`).

## Not tested
- Exact Django column types and foreign-key constraints in production Postgres/DB (`Q-002`, `Q-006`).
