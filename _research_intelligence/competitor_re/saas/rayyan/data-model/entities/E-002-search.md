# E-002 Search
Product term: Search Import Batch · Parent: E-001 Review · Status: documented-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | PK (`searches/{id}`) | `[doc SRC-005]` |
| review_id | integer | yes | - | FK -> E-001.id | `[doc SRC-005]` |
| s3_key | text | yes | - | AWS S3 object key | `[doc SRC-005]` |
| original_filename | text | yes | - | RIS / BibTeX / ENW / CSV | `[doc SRC-005]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-001 Review | N:1 | cascade | `[doc SRC-005]` |
| produces | E-003 Article | 1:N | retain | `[inf] Q-002` |

## Lifecycle
Initialized via presigned URL from `GET /searches/new`, committed via `POST /searches`, removable via `DELETE /searches/{id}`. `[doc SRC-005]`

## Rules
- `R-002`
