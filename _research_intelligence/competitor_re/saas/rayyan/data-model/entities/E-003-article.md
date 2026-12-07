# E-003 Article
Product term: Article · Parent: E-001 Review · Status: documented-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | PK (`article_id`) | `[doc SRC-005]` |
| review_id | integer | yes | - | FK -> E-001.id | `[doc SRC-005]` |
| title | text | yes | - | bibliographic title | `[doc SRC-005]` |
| abstract | text | no | null | indexed for facets & AI | `[doc SRC-005]` |
| duplicate_action | integer | no | null | duplicate resolution state | `[doc SRC-005]` |
| relevance_rating | float | no | null | 1-5 stars (`calculate_ratings`) | `[doc SRC-005]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-001 Review | N:1 | cascade | `[doc SRC-005]` |
| has_many | E-004 Customization | 1:N | cascade | `[doc SRC-005]` |
| has_many | E-006 Fulltext | 1:N | cascade | `[doc SRC-005]` |

## Lifecycle
Created during search ingestion; queried via `SEARCH /results` and `GET /articles`. `[doc SRC-005]`

## Rules
- `R-005`, `R-007`
