# E-003 Article
Product term: Source / Article · Parent: E-002 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK | [doc SRC-007] |
| review_id | integer | yes | - | FK -> E-002 | [doc SRC-007] |
| source_name | string | yes | - | Digital library source | [doc SRC-007] |
| bibtex_key | string | no | null | Reported blank in `#127` | [doc SRC-009] |
| title | text | yes | - | Imported BibTeX title | [doc SRC-007] |
| year | integer | no | null | Publication year | [doc SRC-007] |
| doi | string | no | null | Article DOI | [doc SRC-007] |
| url | string | no | null | Clickable external URL | [doc SRC-007] |
| status | enum | yes | unclassified | `unclassified` \| `accepted` \| `rejected` \| `duplicated` | [doc SRC-010] |
| selection_criterion | string | no | null | Saved criterion for accept/reject | [doc SRC-007] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| has_qa_answers | E-006 | 1:N | cascade | QA scores | [doc SRC-005] |
| has_extractions | E-007 | 1:N | cascade | Extracted field values | [doc SRC-006] |

## Lifecycle
Created in Planning (`E-002`, `E-004`, `E-005`) and populated in Conducting (`E-003`, `E-006`, `E-007`) (`[doc SRC-002]`, `[doc SRC-007]`).

## Not tested
- Exact Django column types and foreign-key constraints in production Postgres/DB (`Q-002`, `Q-006`).
