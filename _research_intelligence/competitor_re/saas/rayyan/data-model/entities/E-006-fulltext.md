# E-006 Fulltext
Product term: Fulltext PDF (My Library) · Parent: E-003 Article · Status: documented-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | PK (`/fulltexts/{id}`) | `[doc SRC-005]` |
| article_id | integer | yes | - | FK -> E-003.id | `[doc SRC-005]` |
| file_key | text | yes | - | filename/storage key | `[doc SRC-005]` |
| size_bytes | integer | yes | - | > 0 | `[doc SRC-005]` |
| metadata_signature | text | no | null | hash signature for MyLibrary match | `[doc SRC-005]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-003 Article | N:1 | cascade | `[doc SRC-005]` |

## Lifecycle
Attached via `POST /api/v1/my_library/import`; download URL fetched via `GET /api/v1/fulltexts/{id}`. `[doc SRC-005]`

## Rules
- `R-008`
