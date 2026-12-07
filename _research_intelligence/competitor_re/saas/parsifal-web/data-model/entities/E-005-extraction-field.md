# E-005 DataExtractionField
Product term: Data Extraction Field · Parent: E-002 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK | [doc SRC-006] |
| review_id | integer | yes | - | FK -> E-002 | [doc SRC-006] |
| name | string | yes | - | Field label | [doc SRC-006] |
| field_type | enum | yes | string | `boolean` \| `string` \| `float` \| `integer` \| `date` \| `select_one` \| `select_many` | [doc SRC-006] |
| predefined_values | text | no | null | Newline-delimited options (`#123`) | [doc SRC-006], [doc SRC-009] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| populated_in | E-007 | 1:N | cascade | Study extractions | [doc SRC-006] |

## Lifecycle
Created in Planning (`E-002`, `E-004`, `E-005`) and populated in Conducting (`E-003`, `E-006`, `E-007`) (`[doc SRC-002]`, `[doc SRC-007]`).

## Not tested
- Exact Django column types and foreign-key constraints in production Postgres/DB (`Q-002`, `Q-006`).
